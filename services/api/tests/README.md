# API Tests

Focused backend tests for the current auth/database foundation.

Current scope:

- configuration loading
- database helper boundaries
- authentication dependency behavior
- request context resolution with mocked database rows
- authorization helper behavior
- safe API errors
- FastAPI app import and health route registration
- current user/workspace context API behavior with dependency overrides

These tests must not call remote Supabase, run migrations, create seed data,
use real secrets, or implement business APIs.
