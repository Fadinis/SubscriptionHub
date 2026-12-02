package com.subscriptionhub.notification;

import com.subscriptionhub.notification.client.SubscriptionClient;
import com.subscriptionhub.notification.controller.NotificationController;
import com.subscriptionhub.notification.repository.NotificationRepository;
import com.subscriptionhub.notification.service.NotificationService;

public class Main {
    public static final int DEFAULT_PORT = 8083;
    public static final String DEFAULT_SUBSCRIPTION_SERVICE_URL = "http://localhost:8082";

    public static void main(String[] args) {
        try {
            int port = resolvePort(DEFAULT_PORT);
            String subscriptionServiceUrl = resolveEnv("SUBSCRIPTION_SERVICE_URL", DEFAULT_SUBSCRIPTION_SERVICE_URL);

            NotificationRepository repository = new NotificationRepository();
            SubscriptionClient subscriptionClient = new SubscriptionClient(subscriptionServiceUrl);
            NotificationService service = new NotificationService(repository, subscriptionClient);
            NotificationController controller = new NotificationController(service);
            controller.start(port);
            System.out.println(" - Subscription Service URL configurada: " + subscriptionServiceUrl);

            Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                System.out.println("[NOTIFICATION-SERVICE] Encerrando servico...");
                controller.stop();
            }));
        } catch (Exception e) {
            System.err.println("[NOTIFICATION-SERVICE] Erro fatal ao iniciar: " + e.getMessage());
            e.printStackTrace();
        }
    }

    private static int resolvePort(int defaultPort) {
        String envPort = System.getenv("PORT");
        if (envPort != null && !envPort.isBlank()) {
            try {
                return Integer.parseInt(envPort.trim());
            } catch (NumberFormatException e) {
                System.err.println("[NOTIFICATION-SERVICE] PORT invalida ('" + envPort + "'), usando padrao " + defaultPort);
            }
        }
        return defaultPort;
    }

    private static String resolveEnv(String name, String fallback) {
        String value = System.getenv(name);
        if (value != null && !value.isBlank()) {
            return value.trim().replaceAll("/+$", "");
        }
        return fallback;
    }
}

