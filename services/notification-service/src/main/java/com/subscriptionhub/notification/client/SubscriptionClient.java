package com.subscriptionhub.notification.client;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.text.SimpleDateFormat;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.TimeZone;

public class SubscriptionClient {
    private static final int DEFAULT_TIMEOUT_SECONDS = 30;
    private final String baseUrl;
    private final int timeoutSeconds;
    private final HttpClient httpClient;
    private final ObjectMapper mapper;

    public SubscriptionClient() {
        this("http://localhost:8082");
    }

    public SubscriptionClient(String baseUrl) {
        this.baseUrl = baseUrl != null ? baseUrl.trim().replaceAll("/+$", "") : "http://localhost:8082";
        this.timeoutSeconds = resolveTimeoutSeconds(DEFAULT_TIMEOUT_SECONDS);
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(timeoutSeconds))
                .followRedirects(HttpClient.Redirect.NORMAL)
                .build();
        this.mapper = new ObjectMapper();
        this.mapper.configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);
        SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd");
        sdf.setTimeZone(TimeZone.getTimeZone("UTC"));
        this.mapper.setDateFormat(sdf);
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

    public List<SubscriptionDto> buscarPorUsuarioId(int usuarioId) {
        String url = baseUrl + "/api/subscriptions/user/" + usuarioId;
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(Duration.ofSeconds(timeoutSeconds))
                .header("Accept", "application/json")
                .GET()
                .build();

        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() == 200) {
                return mapper.readValue(response.body(), new TypeReference<List<SubscriptionDto>>() {});
            } else if (response.statusCode() == 404) {
                return new ArrayList<>();
            } else {
                System.err.println("[SubscriptionClient] Resposta inesperada: " + response.statusCode());
                return new ArrayList<>();
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Requisicao interrompida: " + e.getMessage(), e);
        } catch (IOException e) {
            throw new IllegalStateException("Nao foi possivel conectar ao Subscription Service em " + baseUrl + ".", e);
        }
    }
}

