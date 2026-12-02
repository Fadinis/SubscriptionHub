package com.subscriptionhub.subscription.client;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.Optional;

public class UserClient {
    private static final int DEFAULT_TIMEOUT_SECONDS = 30;
    private final String baseUrl;
    private final int timeoutSeconds;
    private final HttpClient httpClient;
    private final ObjectMapper mapper;

    public UserClient() {
        this("http://localhost:8081");
    }

    public UserClient(String baseUrl) {
        this.baseUrl = baseUrl != null ? baseUrl.trim().replaceAll("/+$", "") : "http://localhost:8081";
        this.timeoutSeconds = resolveTimeoutSeconds(DEFAULT_TIMEOUT_SECONDS);
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(timeoutSeconds))
                .followRedirects(HttpClient.Redirect.NORMAL)
                .build();
        this.mapper = new ObjectMapper();
        this.mapper.configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);
    }

    private static int resolveTimeoutSeconds(int fallback) {
        String envTimeout = System.getenv("HTTP_TIMEOUT_SECONDS");
        if (envTimeout != null && !envTimeout.isBlank()) {
            try {
                int parsed = Integer.parseInt(envTimeout.trim());
                if (parsed > 0) return parsed;
            } catch (NumberFormatException ignored) {
            }
        }
        return fallback;
    }

    public Optional<UserDto> buscarUsuarioPorId(int id) {
        String url = baseUrl + "/api/users/" + id;
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(Duration.ofSeconds(timeoutSeconds))
                .header("Accept", "application/json")
                .GET()
                .build();

        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() == 200) {
                UserDto dto = mapper.readValue(response.body(), UserDto.class);
                return Optional.of(dto);
            } else if (response.statusCode() == 404) {
                return Optional.empty();
            } else {
                System.err.println("[UserClient] Resposta inesperada do User Service: " + response.statusCode());
                return Optional.empty();
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Requisicao ao User Service interrompida: " + e.getMessage(), e);
        } catch (IOException e) {
            throw new IllegalStateException("Nao foi possivel conectar ao User Service em " + baseUrl + ". Verifique se o servico esta ativo.", e);
        }
    }
}

