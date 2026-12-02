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

COPY --from=builder /app/bin ./bin
COPY lib/jackson-*.jar ./lib/
RUN mkdir -p ./services/notification-service/data

ENV PORT=8083
EXPOSE 8083

CMD ["java", "-cp", "bin:lib/*", "com.subscriptionhub.notification.Main"]
