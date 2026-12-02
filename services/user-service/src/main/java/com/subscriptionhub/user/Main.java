package com.subscriptionhub.user;

import com.subscriptionhub.user.controller.UserController;
import com.subscriptionhub.user.repository.UserRepository;
import com.subscriptionhub.user.service.UserService;

public class Main {
    public static final int DEFAULT_PORT = 8081;

    public static void main(String[] args) {
        try {
            int port = resolvePort(DEFAULT_PORT);
            UserRepository repository = new UserRepository();
            UserService service = new UserService(repository);
            UserController controller = new UserController(service);
            controller.start(port);

            Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                System.out.println("[USER-SERVICE] Encerrando servico...");
                controller.stop();
            }));
        } catch (Exception e) {
            System.err.println("[USER-SERVICE] Erro fatal ao iniciar servico: " + e.getMessage());
            e.printStackTrace();
        }
    }

    private static int resolvePort(int defaultPort) {
        String envPort = System.getenv("PORT");
        if (envPort != null && !envPort.isBlank()) {
            try {
                return Integer.parseInt(envPort.trim());
            } catch (NumberFormatException e) {
                System.err.println("[USER-SERVICE] PORT invalida ('" + envPort + "'), usando padrao " + defaultPort);
            }
        }
        return defaultPort;
    }
}

