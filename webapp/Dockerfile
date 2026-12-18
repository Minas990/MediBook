# Build stage: compile Java servlets and package medibook.war
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /app
COPY pom.xml .
RUN mvn -B dependency:go-offline
COPY src ./src
RUN mvn -B clean package -DskipTests

# Runtime stage: Apache Tomcat 10.1 (Jakarta EE 10)
FROM tomcat:10.1-jdk17
RUN rm -rf /usr/local/tomcat/webapps/*
COPY --from=build /app/target/medibook.war /usr/local/tomcat/webapps/medibook.war

# Default to host.docker.internal so the containerized frontend reaches Flask services running on the host
ENV APPOINTMENT_SERVICE_URL=http://host.docker.internal:5001 \
    DOCTOR_SERVICE_URL=http://host.docker.internal:5002 \
    BILLING_SERVICE_URL=http://host.docker.internal:5003 \
    PATIENT_SERVICE_URL=http://host.docker.internal:5004 \
    NOTIFICATION_SERVICE_URL=http://host.docker.internal:5005

EXPOSE 8080
CMD ["catalina.sh", "run"]
