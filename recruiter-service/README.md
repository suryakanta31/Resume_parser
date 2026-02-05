# Recruiter Search Service (Spring Boot)

This is a microservice for the Recruiter Search feature, built with Spring Boot and PostgreSQL.

## Prerequisites
- Java 17+
- Maven (or use `./mvnw` if generated, but we are using installed maven)
- PostgreSQL (running locally on port 5432)

## Configuration
The database configuration is in `src/main/resources/application.properties`.
Default credentials:
- URL: `jdbc:postgresql://localhost:5432/resume_parser_db`
- User: `postgres`
- Pass: `password`

## Running the Application
### Option 1: Using Maven
```bash
mvn spring-boot:run
```

### Option 2: Using IDE
Open this folder (`recruiter-service`) in IntelliJ IDEA, Eclipse, or VS Code (with Java extensions) and run `RecruiterServiceApplication.java`.

## API Endpoints
### Search Candidates
`GET /api/recruiter/search`

Parameters:
- `skills`: Comma-separated list of skills (e.g., `java,python`)
- `minExperience`: Minimum years of experience (e.g., `3`)
- `maxExperience`: Maximum years of experience (e.g., `10`)
- `page`: Page number (default 0)
- `size`: Page size (default 10)

**Example:**
`http://localhost:8080/api/recruiter/search?skills=java,react&minExperience=2`

### Get Candidate Details
`GET /api/recruiter/candidate/{id}`
