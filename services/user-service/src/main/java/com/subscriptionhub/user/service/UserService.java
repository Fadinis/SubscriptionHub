package com.subscriptionhub.user.service;

import com.subscriptionhub.user.model.User;
import com.subscriptionhub.user.model.UserResponse;
import com.subscriptionhub.user.repository.UserRepository;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

public class UserService {
    private final UserRepository repository;

    public UserService(UserRepository repository) {
        this.repository = repository;
    }

    public UserResponse cadastrar(User user) {
        if (user == null) {
            throw new IllegalArgumentException("Dados de usuario nao podem ser nulos.");
        }
        if (user.getNome() == null || user.getNome().trim().isEmpty()) {
            throw new IllegalArgumentException("Nome e obrigatorio.");
        }
        if (user.getEmail() == null || !user.getEmail().contains("@") || user.getEmail().trim().isEmpty()) {
            throw new IllegalArgumentException("Email invalido.");
        }
        if (user.getSenha() == null || user.getSenha().trim().length() < 4) {
            throw new IllegalArgumentException("Senha deve possuir pelo menos 4 caracteres.");
        }

        user.setEmail(user.getEmail().trim().toLowerCase());
        user.setNome(user.getNome().trim());

        if (repository.findByEmail(user.getEmail()).isPresent()) {
            throw new IllegalArgumentException("Email ja cadastrado no sistema: " + user.getEmail());
        }

        if (!isSha256Hex(user.getSenha())) {
            user.setSenha(hashSha256(user.getSenha()));
        }

        User salvo = repository.save(user);
        return UserResponse.fromUser(salvo);
    }

    public Optional<UserResponse> autenticar(String email, String senha) {
        if (email == null || senha == null) {
            return Optional.empty();
        }
        return repository.findByEmail(email.trim().toLowerCase())
                .filter(u -> senhaConfere(u.getSenha(), senha))
                .map(UserResponse::fromUser);
    }

    public static String hashSha256(String raw) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] digest = md.digest(raw.getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder(digest.length * 2);
            for (byte b : digest) {
                sb.append(String.format("%02x", b));
            }
            return sb.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("Algoritmo SHA-256 indisponivel.", e);
        }
    }

    private static boolean isSha256Hex(String value) {
        return value != null && value.matches("^[a-fA-F0-9]{64}$");
    }

    private static boolean senhaConfere(String stored, String provided) {
        if (stored == null || provided == null) {
            return false;
        }
        if (isSha256Hex(stored)) {
            return stored.equalsIgnoreCase(hashSha256(provided));
        }
        return stored.equals(provided);
    }

    public Optional<UserResponse> buscarPorId(int id) {
        return repository.findById(id).map(UserResponse::fromUser);
    }

    public List<UserResponse> listarTodos() {
        return repository.findAll().stream().map(UserResponse::fromUser).collect(Collectors.toList());
    }
}

