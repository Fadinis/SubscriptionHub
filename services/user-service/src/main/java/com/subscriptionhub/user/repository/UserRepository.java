package com.subscriptionhub.user.repository;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.subscriptionhub.user.model.User;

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
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

public class UserRepository {
    private static final String DEFAULT_JSON_PATH = "services/user-service/data/users.json";

    private final File dataFile;
    private final ObjectMapper mapper;
    private final List<User> cache;

    private String jdbcUrl;
    private String dbUser;
    private String dbPassword;
    private boolean postgresEnabled;

    public UserRepository() {
        this(new File(DEFAULT_JSON_PATH), true);
    }

    public UserRepository(File dataFile) {
        this(dataFile, false);
    }

    private UserRepository(File dataFile, boolean allowPostgres) {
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
                        "CREATE TABLE IF NOT EXISTS sh_users (" +
                        "id SERIAL PRIMARY KEY, " +
                        "nome VARCHAR(255) NOT NULL, " +
                        "email VARCHAR(255) NOT NULL UNIQUE, " +
                        "senha VARCHAR(255) NOT NULL)"
                    );
                    this.postgresEnabled = true;
                    seedPostgresSeVazio(conn);
                    System.out.println("[UserRepository] Persistencia PostgreSQL ativa (tabela sh_users).");
                    return;
                } catch (SQLException e) {
                    if (tentativa == 3) throw e;
                    Thread.sleep(1000);
                }
            }
        } catch (Exception e) {
            this.postgresEnabled = false;
            System.err.println("[UserRepository] Falha ao inicializar PostgreSQL, usando fallback JSON: " + e.getMessage());
        }
    }

    private Connection abrirConexao() throws SQLException {
        return DriverManager.getConnection(jdbcUrl, dbUser, dbPassword);
    }

    private void seedPostgresSeVazio(Connection conn) throws SQLException {
        try (Statement st = conn.createStatement();
             ResultSet rs = st.executeQuery("SELECT COUNT(*) FROM sh_users")) {
            if (rs.next() && rs.getInt(1) > 0) {
                return;
            }
        }
        List<User> iniciais = lerListaJson();
        if (iniciais.isEmpty()) {
            iniciais = criarUsuariosPadrao();
        }
        String sql = "INSERT INTO sh_users (id, nome, email, senha) VALUES (?, ?, ?, ?) ON CONFLICT (id) DO NOTHING";
        try (PreparedStatement ps = conn.prepareStatement(sql)) {
            for (User u : iniciais) {
                ps.setInt(1, u.getId());
                ps.setString(2, u.getNome());
                ps.setString(3, u.getEmail().trim().toLowerCase());
                ps.setString(4, u.getSenha());
                ps.addBatch();
            }
            ps.executeBatch();
        }
        try (Statement st = conn.createStatement()) {
            st.execute("SELECT setval(pg_get_serial_sequence('sh_users', 'id'), COALESCE((SELECT MAX(id) FROM sh_users), 1))");
        }
    }

    private List<User> lerListaJson() {
        List<User> lista = new ArrayList<>();
        if (dataFile.exists()) {
            try {
                List<User> parsed = mapper.readValue(dataFile, new TypeReference<List<User>>() {});
                if (parsed != null) {
                    lista.addAll(parsed);
                }
            } catch (IOException e) {
                System.err.println("[UserRepository] Falha ao carregar dados JSON: " + e.getMessage());
            }
        }
        return lista;
    }

    private List<User> criarUsuariosPadrao() {
        List<User> padrao = new ArrayList<>();
        padrao.add(new User(1, "Joao Silva", "joao@email.com", "8c648aa96f8bf4d981fa148e487a1cb7a2ea32234cd4f5c7fb8fc8fb3e7be4fb"));
        padrao.add(new User(2, "Maria Santos", "maria@email.com", "c97ba1396eeec7b40da60322df1b12232c94170ffea0e532b5206cd8c935b8a4"));
        padrao.add(new User(3, "Bill Laelil", "admin", "8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92"));
        return padrao;
    }

    private synchronized void carregarJson() {
        cache.clear();
        cache.addAll(lerListaJson());
        if (cache.isEmpty()) {
            cache.addAll(criarUsuariosPadrao());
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
            System.err.println("[UserRepository] Falha ao salvar dados: " + e.getMessage());
        }
    }

    public synchronized List<User> findAll() {
        if (!postgresEnabled) {
            return new ArrayList<>(cache);
        }
        List<User> result = new ArrayList<>();
        String sql = "SELECT id, nome, email, senha FROM sh_users ORDER BY id ASC";
        try (Connection conn = abrirConexao();
             PreparedStatement ps = conn.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {
            while (rs.next()) {
                result.add(mapRow(rs));
            }
        } catch (SQLException e) {
            System.err.println("[UserRepository] Erro ao listar usuarios no PostgreSQL: " + e.getMessage());
        }
        return result;
    }

    public synchronized Optional<User> findById(int id) {
        if (!postgresEnabled) {
            return cache.stream().filter(u -> u.getId() == id).findFirst();
        }
        String sql = "SELECT id, nome, email, senha FROM sh_users WHERE id = ?";
        try (Connection conn = abrirConexao(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setInt(1, id);
            try (ResultSet rs = ps.executeQuery()) {
                if (rs.next()) {
                    return Optional.of(mapRow(rs));
                }
            }
        } catch (SQLException e) {
            System.err.println("[UserRepository] Erro ao buscar usuario por ID no PostgreSQL: " + e.getMessage());
        }
        return Optional.empty();
    }

    public synchronized Optional<User> findByEmail(String email) {
        if (email == null) return Optional.empty();
        if (!postgresEnabled) {
            return cache.stream().filter(u -> u.getEmail().equalsIgnoreCase(email.trim())).findFirst();
        }
        String sql = "SELECT id, nome, email, senha FROM sh_users WHERE LOWER(email) = LOWER(?)";
        try (Connection conn = abrirConexao(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, email.trim());
            try (ResultSet rs = ps.executeQuery()) {
                if (rs.next()) {
                    return Optional.of(mapRow(rs));
                }
            }
        } catch (SQLException e) {
            System.err.println("[UserRepository] Erro ao buscar usuario por email no PostgreSQL: " + e.getMessage());
        }
        return Optional.empty();
    }

    public synchronized User save(User user) {
        if (!postgresEnabled) {
            if (user.getId() <= 0) {
                int maxId = cache.stream().mapToInt(User::getId).max().orElse(0);
                user.setId(maxId + 1);
            } else {
                cache.removeIf(u -> u.getId() == user.getId());
            }
            cache.add(user);
            salvarJson();
            return user;
        }
        try (Connection conn = abrirConexao()) {
            if (user.getId() <= 0) {
                String sql = "INSERT INTO sh_users (nome, email, senha) VALUES (?, ?, ?) RETURNING id";
                try (PreparedStatement ps = conn.prepareStatement(sql)) {
                    ps.setString(1, user.getNome());
                    ps.setString(2, user.getEmail());
                    ps.setString(3, user.getSenha());
                    try (ResultSet rs = ps.executeQuery()) {
                        if (rs.next()) {
                            user.setId(rs.getInt(1));
                        }
                    }
                }
            } else {
                String sql = "UPDATE sh_users SET nome = ?, email = ?, senha = ? WHERE id = ?";
                try (PreparedStatement ps = conn.prepareStatement(sql)) {
                    ps.setString(1, user.getNome());
                    ps.setString(2, user.getEmail());
                    ps.setString(3, user.getSenha());
                    ps.setInt(4, user.getId());
                    int updated = ps.executeUpdate();
                    if (updated == 0) {
                        String ins = "INSERT INTO sh_users (id, nome, email, senha) VALUES (?, ?, ?, ?)";
                        try (PreparedStatement psIns = conn.prepareStatement(ins)) {
                            psIns.setInt(1, user.getId());
                            psIns.setString(2, user.getNome());
                            psIns.setString(3, user.getEmail());
                            psIns.setString(4, user.getSenha());
                            psIns.executeUpdate();
                        }
                    }
                }
            }
        } catch (SQLException e) {
            throw new IllegalStateException("Erro ao persistir usuario no PostgreSQL: " + e.getMessage(), e);
        }
        return user;
    }

    private static User mapRow(ResultSet rs) throws SQLException {
        return new User(
                rs.getInt("id"),
                rs.getString("nome"),
                rs.getString("email"),
                rs.getString("senha")
        );
    }
}
