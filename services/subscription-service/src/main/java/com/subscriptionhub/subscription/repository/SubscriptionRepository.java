package com.subscriptionhub.subscription.repository;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.subscriptionhub.subscription.model.Periodicidade;
import com.subscriptionhub.subscription.model.Subscription;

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
import java.sql.Types;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Date;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

public class SubscriptionRepository {
    private static final String DEFAULT_JSON_PATH = "services/subscription-service/data/subscriptions.json";

    private final File dataFile;
    private final ObjectMapper mapper;
    private final List<Subscription> cache;

    private String jdbcUrl;
    private String dbUser;
    private String dbPassword;
    private boolean postgresEnabled;

    public SubscriptionRepository() {
        this(new File(DEFAULT_JSON_PATH), true);
    }

    public SubscriptionRepository(File dataFile) {
        this(dataFile, false);
    }

    private SubscriptionRepository(File dataFile, boolean allowPostgres) {
        this.dataFile = dataFile;
        this.mapper = new ObjectMapper();
        this.mapper.enable(SerializationFeature.INDENT_OUTPUT);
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
                        "CREATE TABLE IF NOT EXISTS sh_subscriptions (" +
                        "id SERIAL PRIMARY KEY, " +
                        "usuario_id INT NOT NULL, " +
                        "nome_servico VARCHAR(255) NOT NULL, " +
                        "valor DOUBLE PRECISION NOT NULL, " +
                        "data_vencimento BIGINT, " +
                        "status VARCHAR(50) NOT NULL, " +
                        "categoria VARCHAR(100), " +
                        "periodicidade VARCHAR(50) NOT NULL)"
                    );
                    this.postgresEnabled = true;
                    seedPostgresSeVazio(conn);
                    System.out.println("[SubscriptionRepository] Persistencia PostgreSQL ativa (tabela sh_subscriptions).");
                    return;
                } catch (SQLException e) {
                    if (tentativa == 3) throw e;
                    Thread.sleep(1000);
                }
            }
        } catch (Exception e) {
            this.postgresEnabled = false;
            System.err.println("[SubscriptionRepository] Falha ao inicializar PostgreSQL, usando fallback JSON: " + e.getMessage());
        }
    }

    private Connection abrirConexao() throws SQLException {
        return DriverManager.getConnection(jdbcUrl, dbUser, dbPassword);
    }

    private void seedPostgresSeVazio(Connection conn) throws SQLException {
        try (Statement st = conn.createStatement();
             ResultSet rs = st.executeQuery("SELECT COUNT(*) FROM sh_subscriptions")) {
            if (rs.next() && rs.getInt(1) > 0) {
                return;
            }
        }
        List<Subscription> iniciais = lerListaJson();
        if (iniciais.isEmpty()) {
            iniciais = criarAssinaturasPadrao();
        }
        String sql = "INSERT INTO sh_subscriptions (id, usuario_id, nome_servico, valor, data_vencimento, status, categoria, periodicidade) "
                   + "VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (id) DO NOTHING";
        try (PreparedStatement ps = conn.prepareStatement(sql)) {
            for (Subscription s : iniciais) {
                ps.setInt(1, s.getId());
                ps.setInt(2, s.getUsuarioId());
                ps.setString(3, s.getNomeServico());
                ps.setDouble(4, s.getValor());
                if (s.getDataVencimento() != null) {
                    ps.setLong(5, s.getDataVencimento().getTime());
                } else {
                    ps.setNull(5, Types.BIGINT);
                }
                ps.setString(6, s.getStatus() != null ? s.getStatus() : "ATIVA");
                ps.setString(7, s.getCategoria());
                ps.setString(8, (s.getPeriodicidade() != null ? s.getPeriodicidade() : Periodicidade.MENSAL).name());
                ps.addBatch();
            }
            ps.executeBatch();
        }
        try (Statement st = conn.createStatement()) {
            st.execute("SELECT setval(pg_get_serial_sequence('sh_subscriptions', 'id'), COALESCE((SELECT MAX(id) FROM sh_subscriptions), 1))");
        }
    }

    private List<Subscription> lerListaJson() {
        List<Subscription> lista = new ArrayList<>();
        if (dataFile.exists()) {
            try {
                List<Subscription> parsed = mapper.readValue(dataFile, new TypeReference<List<Subscription>>() {});
                if (parsed != null) {
                    lista.addAll(parsed);
                }
            } catch (IOException e) {
                System.err.println("[SubscriptionRepository] Erro ao carregar JSON: " + e.getMessage());
            }
        }
        return lista;
    }

    private List<Subscription> criarAssinaturasPadrao() {
        List<Subscription> padrao = new ArrayList<>();
        Calendar cal = Calendar.getInstance();
        cal.add(Calendar.DAY_OF_MONTH, 2);
        Date vencimentoProximo = cal.getTime();
        cal.add(Calendar.DAY_OF_MONTH, 20);
        Date vencimentoDistante = cal.getTime();
        padrao.add(new Subscription(1, 1, "Netflix Premium", 55.90, vencimentoProximo, "ATIVA", "Streaming", Periodicidade.MENSAL));
        padrao.add(new Subscription(2, 1, "Spotify Familia", 34.90, vencimentoDistante, "ATIVA", "Musica", Periodicidade.MENSAL));
        return padrao;
    }

    private synchronized void carregarJson() {
        cache.clear();
        cache.addAll(lerListaJson());
        if (cache.isEmpty()) {
            cache.addAll(criarAssinaturasPadrao());
            salvarJson();
        }
    }

    private synchronized void salvarJson() {
        try {
            if (dataFile.getParentFile() != null && !dataFile.getParentFile().exists()) {
                dataFile.getParentFile().mkdirs();
            }
            mapper.writeValue(dataFile, cache);
        } catch (IOException e) {
            System.err.println("[SubscriptionRepository] Erro ao salvar: " + e.getMessage());
        }
    }

    public synchronized List<Subscription> findAll() {
        if (!postgresEnabled) {
            return new ArrayList<>(cache);
        }
        List<Subscription> result = new ArrayList<>();
        String sql = "SELECT id, usuario_id, nome_servico, valor, data_vencimento, status, categoria, periodicidade FROM sh_subscriptions ORDER BY id ASC";
        try (Connection conn = abrirConexao();
             PreparedStatement ps = conn.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {
            while (rs.next()) {
                result.add(mapRow(rs));
            }
        } catch (SQLException e) {
            System.err.println("[SubscriptionRepository] Erro ao listar no PostgreSQL: " + e.getMessage());
        }
        return result;
    }

    public synchronized Optional<Subscription> findById(int id) {
        if (!postgresEnabled) {
            return cache.stream().filter(s -> s.getId() == id).findFirst();
        }
        String sql = "SELECT id, usuario_id, nome_servico, valor, data_vencimento, status, categoria, periodicidade FROM sh_subscriptions WHERE id = ?";
        try (Connection conn = abrirConexao(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setInt(1, id);
            try (ResultSet rs = ps.executeQuery()) {
                if (rs.next()) {
                    return Optional.of(mapRow(rs));
                }
            }
        } catch (SQLException e) {
            System.err.println("[SubscriptionRepository] Erro ao buscar por ID no PostgreSQL: " + e.getMessage());
        }
        return Optional.empty();
    }

    public synchronized List<Subscription> findByUsuarioId(int usuarioId) {
        if (!postgresEnabled) {
            return cache.stream().filter(s -> s.getUsuarioId() == usuarioId).collect(Collectors.toList());
        }
        List<Subscription> result = new ArrayList<>();
        String sql = "SELECT id, usuario_id, nome_servico, valor, data_vencimento, status, categoria, periodicidade FROM sh_subscriptions WHERE usuario_id = ? ORDER BY id ASC";
        try (Connection conn = abrirConexao(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setInt(1, usuarioId);
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    result.add(mapRow(rs));
                }
            }
        } catch (SQLException e) {
            System.err.println("[SubscriptionRepository] Erro ao buscar por usuario no PostgreSQL: " + e.getMessage());
        }
        return result;
    }

    public synchronized Subscription save(Subscription sub) {
        if (!postgresEnabled) {
            if (sub.getId() <= 0) {
                int maxId = cache.stream().mapToInt(Subscription::getId).max().orElse(0);
                sub.setId(maxId + 1);
            } else {
                cache.removeIf(s -> s.getId() == sub.getId());
            }
            cache.add(sub);
            salvarJson();
            return sub;
        }
        try (Connection conn = abrirConexao()) {
            if (sub.getId() <= 0) {
                String sql = "INSERT INTO sh_subscriptions (usuario_id, nome_servico, valor, data_vencimento, status, categoria, periodicidade) VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING id";
                try (PreparedStatement ps = conn.prepareStatement(sql)) {
                    bindFields(ps, sub);
                    try (ResultSet rs = ps.executeQuery()) {
                        if (rs.next()) {
                            sub.setId(rs.getInt(1));
                        }
                    }
                }
            } else {
                String sql = "UPDATE sh_subscriptions SET usuario_id = ?, nome_servico = ?, valor = ?, data_vencimento = ?, status = ?, categoria = ?, periodicidade = ? WHERE id = ?";
                try (PreparedStatement ps = conn.prepareStatement(sql)) {
                    bindFields(ps, sub);
                    ps.setInt(8, sub.getId());
                    int updated = ps.executeUpdate();
                    if (updated == 0) {
                        String ins = "INSERT INTO sh_subscriptions (usuario_id, nome_servico, valor, data_vencimento, status, categoria, periodicidade, id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)";
                        try (PreparedStatement psIns = conn.prepareStatement(ins)) {
                            bindFields(psIns, sub);
                            psIns.setInt(8, sub.getId());
                            psIns.executeUpdate();
                        }
                    }
                }
            }
        } catch (SQLException e) {
            throw new IllegalStateException("Erro ao salvar assinatura no PostgreSQL: " + e.getMessage(), e);
        }
        return sub;
    }

    public synchronized boolean deleteById(int id) {
        if (!postgresEnabled) {
            boolean removed = cache.removeIf(s -> s.getId() == id);
            if (removed) {
                salvarJson();
            }
            return removed;
        }
        String sql = "DELETE FROM sh_subscriptions WHERE id = ?";
        try (Connection conn = abrirConexao(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setInt(1, id);
            return ps.executeUpdate() > 0;
        } catch (SQLException e) {
            System.err.println("[SubscriptionRepository] Erro ao excluir assinatura no PostgreSQL: " + e.getMessage());
            return false;
        }
    }

    private static void bindFields(PreparedStatement ps, Subscription sub) throws SQLException {
        ps.setInt(1, sub.getUsuarioId());
        ps.setString(2, sub.getNomeServico());
        ps.setDouble(3, sub.getValor());
        if (sub.getDataVencimento() != null) {
            ps.setLong(4, sub.getDataVencimento().getTime());
        } else {
            ps.setNull(4, Types.BIGINT);
        }
        ps.setString(5, sub.getStatus() != null ? sub.getStatus() : "ATIVA");
        ps.setString(6, sub.getCategoria());
        ps.setString(7, (sub.getPeriodicidade() != null ? sub.getPeriodicidade() : Periodicidade.MENSAL).name());
    }

    private static Subscription mapRow(ResultSet rs) throws SQLException {
        long ts = rs.getLong("data_vencimento");
        Date venc = rs.wasNull() ? null : new Date(ts);
        String perStr = rs.getString("periodicidade");
        Periodicidade per;
        try {
            per = perStr != null ? Periodicidade.valueOf(perStr) : Periodicidade.MENSAL;
        } catch (IllegalArgumentException e) {
            per = Periodicidade.MENSAL;
        }
        return new Subscription(
                rs.getInt("id"),
                rs.getInt("usuario_id"),
                rs.getString("nome_servico"),
                rs.getDouble("valor"),
                venc,
                rs.getString("status"),
                rs.getString("categoria"),
                per
        );
    }
}
