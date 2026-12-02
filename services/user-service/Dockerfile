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

COPY --from=builder /app/bin ./bin
COPY lib/jackson-*.jar ./lib/
COPY services/user-service/data ./services/user-service/data

ENV PORT=8081
EXPOSE 8081

CMD ["java", "-cp", "bin:lib/*", "com.subscriptionhub.user.Main"]
