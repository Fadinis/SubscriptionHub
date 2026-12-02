FROM eclipse-temurin:21-jdk-alpine AS builder
WORKDIR /app

COPY lib ./lib
COPY services/subscription-service/src/main/java ./services/subscription-service/src/main/java

RUN mkdir -p bin \
    && find services/subscription-service/src/main/java -name "*.java" > sources.txt \
    && javac -encoding UTF-8 -cp "lib/*" -d bin @sources.txt \
    && rm -f sources.txt

FROM eclipse-temurin:21-jre-alpine
WORKDIR /app

RUN addgroup -S appgroup && adduser -S appuser -G appgroup

COPY --from=builder /app/bin ./bin
COPY lib/jackson-*.jar lib/postgresql-*.jar ./lib/
COPY services/subscription-service/data ./services/subscription-service/data

RUN chown -R appuser:appgroup /app
USER appuser

ENV PORT=8082
EXPOSE 8082

CMD ["java", "-XX:MaxRAMPercentage=75.0", "-cp", "bin:lib/*", "com.subscriptionhub.subscription.Main"]
