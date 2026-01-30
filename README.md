# URL Shortener

I built this URL shortening web application using Django for a take-home assignment. Users can register, create short URLs, and track how many times each link is clicked.

## What I Built

### Core Features
- User registration and login using Django's built-in authentication
- URL shortening with automatic short code generation
- Dashboard showing all URLs created by the logged-in user
- Click counting for each short URL
- Edit and delete for URLs you own
- Short URLs redirect to the original long URL

### Extra Features
- Custom aliases so you can choose your own short code instead of auto-generated ones
- Expiration dates for URLs that should stop working after a certain time
- QR code generation for each short URL

## How It Works

### Short Code Generation
I use base62 encoding to create short codes. Here's the process:
1. Take the original URL and combine it with the user ID
2. Hash it using MD5
3. Convert the hash to base62 (using 0-9, A-Z, a-z)
4. Take the first 7 characters

This gives me 62^7 possible combinations which is around 3.5 trillion URLs. If there's a collision I retry with a slight variation.

### Database Design
I keep everything simple with just one main model called ShortURL:
- Links to the Django User who created it
- Stores the original URL and the short key
- Has a click counter that increments atomically using Django's F() expressions
- Tracks creation and update times
- Optional expiration date

The short_key field has a unique constraint and database index for fast lookups.

## Setup Instructions

I used uv for dependency management. Here's how to run it locally:

### Quick Start (Using Environment Variables)

1. **Copy the environment template:**
```bash
cp .env.example .env
```

2. **Install dependencies:**
```bash
uv sync
```

3. **Run migrations:**
```bash
uv run python manage.py migrate
```

4. **Start the server:**
```bash
uv run python manage.py runserver
```

5. **Open http://127.0.0.1:8000 in your browser**

### Alternative: Run Without .env File

The project works without creating a `.env` file (uses default development settings):

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

### Environment Variables

The `.env` file contains:
- `SECRET_KEY`: Django secret key (defaults to development key if not set)
- `DEBUG`: Debug mode (defaults to True)
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts

**Note**: For this assignment, I've included default development values that work out of the box. In production, these would be properly secured.

## How I Tested It

I manually tested these scenarios:

1. **User Registration**: Created multiple accounts to verify registration works
2. **Login/Logout**: Checked authentication flow and redirects
3. **Create URL**: Made several short URLs with both auto-generated and custom aliases
4. **Redirect**: Clicked short URLs to verify they redirect correctly
5. **Click Counter**: Opened short URLs multiple times and confirmed the counter increments
6. **User Isolation**: Logged in as different users and verified each user only sees their own URLs
7. **Edit/Delete**: Tested that users can only edit/delete their own URLs
8. **Expiration**: Created URLs with past expiration dates to verify they show the expired page
9. **QR Codes**: Generated QR codes and scanned them with my phone
10. **Custom Alias Validation**: Tried duplicate aliases and special characters to test validation

I also wrote some basic tests in shortener/tests.py covering the main functionality.

## Optional Docker Usage

I included a Dockerfile if you want to run it in a container, but it's completely optional:

```bash
docker build -t urlshortener .
docker run -p 8000:8000 urlshortener
```

## Tech Stack

- Python 3.12
- Django 6.0.1
- SQLite (for development)
- qrcode library for QR code generation
- Plain Django templates (no frontend framework)

## Assumptions I Made

- SQLite is fine for development and demo purposes
- Users must be logged in to create/manage URLs but anyone can use the short URLs
- URL expiration is checked when someone tries to access it, not on a schedule
- Click counting is more important than perfect accuracy, so I use atomic database operations
- Short codes are case-sensitive

## What Could Be Improved

If I had more time, I would add:
- Unit tests for edge cases
- Rate limiting to prevent abuse
- Analytics dashboard with charts
- PostgreSQL configuration for production
- URL validation to block malicious links
- Pagination for users with many URLs

## Security Note

This project demonstrates environment variable usage for configuration management:
- Settings are read from environment variables with sensible defaults
- `.env` file is gitignored (never committed)
- `.env.example` shows required configuration without exposing secrets
- In production, I would use:
  - Strong randomly-generated SECRET_KEY
  - `DEBUG=False`
  - Proper ALLOWED_HOSTS configuration
  - Secrets manager (AWS Secrets Manager, Azure Key Vault, etc.)
  - HTTPS enforcement
  - CSRF and security middleware properly configured
- Search functionality in the dashboard
- API endpoints for programmatic access

## Project Structure

```
urlshortener/
├── accounts/          # User authentication app
├── config/            # Django settings
├── shortener/         # Main URL shortening app
├── templates/         # HTML templates
├── manage.py          # Django management script
├── pyproject.toml     # Dependencies
└── README.md
```

## Environment Variables

For production, you should set these in a .env file:
- SECRET_KEY (Django secret key)
- DEBUG (set to False)
- ALLOWED_HOSTS (your domain)
- DATABASE_URL (if using PostgreSQL)

See .env.example for reference.
