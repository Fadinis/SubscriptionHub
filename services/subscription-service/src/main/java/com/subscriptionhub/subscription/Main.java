package com.subscriptionhub.subscription;

import com.subscriptionhub.subscription.client.UserClient;
import com.subscriptionhub.subscription.controller.SubscriptionController;
import com.subscriptionhub.subscription.repository.SubscriptionRepository;
import com.subscriptionhub.subscription.service.SubscriptionService;

public class Main {
    public static final int DEFAULT_PORT = 8082;
    public static final String DEFAULT_USER_SERVICE_URL = "http://localhost:8081";

    public static void main(String[] args) {
        try {
            int port = resolvePort(DEFAULT_PORT);
            String userServiceUrl = resolveEnv("USER_SERVICE_URL", DEFAULT_USER_SERVICE_URL);

            SubscriptionRepository repository = new SubscriptionRepository();
            UserClient userClient = new UserClient(userServiceUrl);
            SubscriptionService service = new SubscriptionService(repository, userClient);
            SubscriptionController controller = new SubscriptionController(service);
            controller.start(port);
            System.out.println(" - User Service URL configurada: " + userServiceUrl);

            Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                System.out.println("[SUBSCRIPTION-SERVICE] Encerrando servico...");
                controller.stop();
            }));
        } catch (Exception e) {
            System.err.println("[SUBSCRIPTION-SERVICE] Erro fatal ao iniciar: " + e.getMessage());
            e.printStackTrace();
        }
    }

    private static int resolvePort(int defaultPort) {
        String envPort = System.getenv("PORT");
        if (envPort != null && !envPort.isBlank()) {
            try {
                return Integer.parseInt(envPort.trim());
            } catch (NumberFormatException e) {
                System.err.println("[SUBSCRIPTION-SERVICE] PORT invalida ('" + envPort + "'), usando padrao " + defaultPort);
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

