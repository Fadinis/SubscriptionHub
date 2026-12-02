FROM eclipse-temurin:21-jdk-alpine AS builder
WORKDIR /app

COPY lib ./lib
COPY services/notification-service/src/main/java ./services/notification-service/src/main/java

RUN mkdir -p bin \
    && find services/notification-service/src/main/java -name "*.java" > sources.txt \
    && javac -encoding UTF-8 -cp "lib/*" -d bin @sources.txt \
    && rm -f sources.txt

FROM eclipse-temurin:21-jre-alpine
WORKDIR /app

RUN addgroup -S appgroup && adduser -S appuser -G appgroup

COPY --from=builder /app/bin ./bin
COPY lib/jackson-*.jar lib/postgresql-*.jar ./lib/
RUN mkdir -p ./services/notification-service/data && chown -R appuser:appgroup /app
USER appuser

ENV PORT=8083
EXPOSE 8083

CMD ["java", "-XX:MaxRAMPercentage=75.0", "-cp", "bin:lib/*", "com.subscriptionhub.notification.Main"]
