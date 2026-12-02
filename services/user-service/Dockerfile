FROM eclipse-temurin:21-jdk-alpine AS builder
WORKDIR /app

COPY lib ./lib
COPY services/user-service/src/main/java ./services/user-service/src/main/java

RUN mkdir -p bin \
    && find services/user-service/src/main/java -name "*.java" > sources.txt \
    && javac -encoding UTF-8 -cp "lib/*" -d bin @sources.txt \
    && rm -f sources.txt

FROM eclipse-temurin:21-jre-alpine
WORKDIR /app

RUN addgroup -S appgroup && adduser -S appuser -G appgroup

COPY --from=builder /app/bin ./bin
COPY lib/jackson-*.jar lib/postgresql-*.jar ./lib/
COPY services/user-service/data ./services/user-service/data

RUN chown -R appuser:appgroup /app
USER appuser

ENV PORT=8081
EXPOSE 8081

CMD ["java", "-XX:MaxRAMPercentage=75.0", "-cp", "bin:lib/*", "com.subscriptionhub.user.Main"]
