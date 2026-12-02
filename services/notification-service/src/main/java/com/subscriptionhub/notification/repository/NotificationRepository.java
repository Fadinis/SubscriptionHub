package com.subscriptionhub.notification.repository;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.subscriptionhub.notification.model.Notification;

import java.io.File;
import java.io.IOException;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Optional;
import java.util.TimeZone;
import java.util.stream.Collectors;

public class NotificationRepository {
    private static final String DEFAULT_JSON_PATH = "services/notification-service/data/notifications.json";

    private final File dataFile;
    private final ObjectMapper mapper;
    private final List<Notification> cache;

    private String jdbcUrl;
    private String dbUser;
    private String dbPassword;
    private boolean postgresEnabled;

    public NotificationRepository() {
        this(new File(DEFAULT_JSON_PATH), true);
    }

    public NotificationRepository(File dataFile) {
        this(dataFile, false);
    }

    private NotificationRepository(File dataFile, boolean allowPostgres) {
        this.dataFile = dataFile;
        this.mapper = new ObjectMapper();
        this.mapper.enable(SerializationFeature.INDENT_OUTPUT);
        SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss");
        sdf.setTimeZone(TimeZone.getTimeZone("UTC"));
        this.mapper.setDateFormat(sdf);
        this.cache = new ArrayList<>();

        if (allowPostgres) {
            inicializarPostgres();
        }
        if (!postgresEnabled) {
            carregarJson();
        }
    }

    private void inicializarPostgres() {
        String databaseUrl = System.getenv("DATABASE_URL");
        if (databaseUrl == null || databaseUrl.isBlank()) {
            return;
        }
        try {
            Class.forName("org.postgresql.Driver");
            URI uri = URI.create(databaseUrl.trim());
            String host = uri.getHost();
            int port = uri.getPort() > 0 ? uri.getPort() : 5432;
            String path = uri.getPath();
            String query = uri.getRawQuery();

            String rawUserInfo = uri.getRawUserInfo();
            if (rawUserInfo != null && rawUserInfo.contains(":")) {
                String[] parts = rawUserInfo.split(":", 2);
                this.dbUser = URLDecoder.decode(parts[0], StandardCharsets.UTF_8);
                this.dbPassword = URLDecoder.decode(parts[1], StandardCharsets.UTF_8);
            }
            this.jdbcUrl = "jdbc:postgresql://" + host + ":" + port + path
                    + (query != null && !query.isBlank() ? "?" + query : "");

            for (int tentativa = 1; tentativa <= 3; tentativa++) {
                try (Connection conn = abrirConexao(); Statement st = conn.createStatement()) {
                    st.execute(
                        "CREATE TABLE IF NOT EXISTS sh_notifications (" +
                        "id SERIAL PRIMARY KEY, " +
                        "usuario_id INT NOT NULL, " +
                        "assinatura_id INT NOT NULL, " +
                        "mensagem TEXT NOT NULL, " +
                        "data_criacao BIGINT NOT NULL, " +
                        "lida BOOLEAN NOT NULL DEFAULT FALSE)"
                    );
                    this.postgresEnabled = true;
                    System.out.println("[NotificationRepository] Persistencia PostgreSQL ativa (tabela sh_notifications).");
                    return;
                } catch (SQLException e) {
                    if (tentativa == 3) throw e;
                    Thread.sleep(1000);
                }
            }
        } catch (Exception e) {
            this.postgresEnabled = false;
            System.err.println("[NotificationRepository] Falha ao inicializar PostgreSQL, usando fallback JSON: " + e.getMessage());
        }
    }

    private Connection abrirConexao() throws SQLException {
        return DriverManager.getConnection(jdbcUrl, dbUser, dbPassword);
    }

    private synchronized void carregarJson() {
        cache.clear();
        if (dataFile.exists()) {
            try {
                List<Notification> list = mapper.readValue(dataFile, new TypeReference<List<Notification>>() {});
                if (list != null) {
                    cache.addAll(list);
                }
            } catch (IOException e) {
                System.err.println("[NotificationRepository] Erro ao carregar: " + e.getMessage());
            }
        }
    }

    private synchronized void salvarJson() {
        try {
            if (dataFile.getParentFile() != null && !dataFile.getParentFile().exists()) {
                dataFile.getParentFile().mkdirs();
            }
            mapper.writeValue(dataFile, cache);
        } catch (IOException e) {
            System.err.println("[NotificationRepository] Erro ao salvar: " + e.getMessage());
        }
    }

    public synchronized List<Notification> findAll() {
        if (!postgresEnabled) {
            return new ArrayList<>(cache);
        }
        List<Notification> result = new ArrayList<>();
        String sql = "SELECT id, usuario_id, assinatura_id, mensagem, data_criacao, lida FROM sh_notifications ORDER BY id ASC";
        try (Connection conn = abrirConexao();
             PreparedStatement ps = conn.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {
            while (rs.next()) {
                result.add(mapRow(rs));
            }
        } catch (SQLException e) {
            System.err.println("[NotificationRepository] Erro ao listar no PostgreSQL: " + e.getMessage());
        }
        return result;
    }

    public synchronized Optional<Notification> findById(int id) {
        if (!postgresEnabled) {
            return cache.stream().filter(n -> n.getId() == id).findFirst();
        }
        String sql = "SELECT id, usuario_id, assinatura_id, mensagem, data_criacao, lida FROM sh_notifications WHERE id = ?";
        try (Connection conn = abrirConexao(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setInt(1, id);
            try (ResultSet rs = ps.executeQuery()) {
                if (rs.next()) {
                    return Optional.of(mapRow(rs));
                }
            }
        } catch (SQLException e) {
            System.err.println("[NotificationRepository] Erro ao buscar por ID no PostgreSQL: " + e.getMessage());
        }
        return Optional.empty();
    }

    public synchronized List<Notification> findByUsuarioId(int usuarioId) {
        if (!postgresEnabled) {
            return cache.stream().filter(n -> n.getUsuarioId() == usuarioId).collect(Collectors.toList());
        }
        List<Notification> result = new ArrayList<>();
        String sql = "SELECT id, usuario_id, assinatura_id, mensagem, data_criacao, lida FROM sh_notifications WHERE usuario_id = ? ORDER BY id ASC";
        try (Connection conn = abrirConexao(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setInt(1, usuarioId);
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    result.add(mapRow(rs));
                }
            }
        } catch (SQLException e) {
            System.err.println("[NotificationRepository] Erro ao buscar por usuario no PostgreSQL: " + e.getMessage());
        }
        return result;
    }

    public synchronized Notification save(Notification notif) {
        if (!postgresEnabled) {
            if (notif.getId() <= 0) {
                int maxId = cache.stream().mapToInt(Notification::getId).max().orElse(0);
                notif.setId(maxId + 1);
            } else {
                cache.removeIf(n -> n.getId() == notif.getId());
            }
            cache.add(notif);
            salvarJson();
            return notif;
        }
        long dataMillis = notif.getDataCriacao() != null ? notif.getDataCriacao().getTime() : System.currentTimeMillis();
        try (Connection conn = abrirConexao()) {
            if (notif.getId() <= 0) {
                String sql = "INSERT INTO sh_notifications (usuario_id, assinatura_id, mensagem, data_criacao, lida) VALUES (?, ?, ?, ?, ?) RETURNING id";
                try (PreparedStatement ps = conn.prepareStatement(sql)) {
                    ps.setInt(1, notif.getUsuarioId());
                    ps.setInt(2, notif.getAssinaturaId());
                    ps.setString(3, notif.getMensagem());
                    ps.setLong(4, dataMillis);
                    ps.setBoolean(5, notif.isLida());
                    try (ResultSet rs = ps.executeQuery()) {
                        if (rs.next()) {
                            notif.setId(rs.getInt(1));
                        }
                    }
                }
            } else {
                String sql = "UPDATE sh_notifications SET usuario_id = ?, assinatura_id = ?, mensagem = ?, data_criacao = ?, lida = ? WHERE id = ?";
                try (PreparedStatement ps = conn.prepareStatement(sql)) {
                    ps.setInt(1, notif.getUsuarioId());
                    ps.setInt(2, notif.getAssinaturaId());
                    ps.setString(3, notif.getMensagem());
                    ps.setLong(4, dataMillis);
                    ps.setBoolean(5, notif.isLida());
                    ps.setInt(6, notif.getId());
                    ps.executeUpdate();
                }
            }
        } catch (SQLException e) {
            throw new IllegalStateException("Erro ao salvar notificacao no PostgreSQL: " + e.getMessage(), e);
        }
        return notif;
    }

    private static Notification mapRow(ResultSet rs) throws SQLException {
        return new Notification(
                rs.getInt("id"),
                rs.getInt("usuario_id"),
                rs.getInt("assinatura_id"),
                rs.getString("mensagem"),
                new Date(rs.getLong("data_criacao")),
                rs.getBoolean("lida")
        );
    }
}
