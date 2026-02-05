---
title: Todo Web Application API
emoji: ✅
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
---

# Todo Web Application API

This is a FastAPI-based backend for a todo application with AI-powered chat functionality.

## Features

- User authentication (register/login with JWT)
- Task management (create, read, update, delete tasks)
- AI-powered chat assistant for task management
- Conversation history tracking

## API Endpoints

- `/api/v1/auth/register` - Register a new user
- `/api/v1/auth/login` - Login and get JWT token
- `/api/v1/users/{user_id}/tasks` - Manage tasks for a user
- `/api/v1/chat/{user_id}` - Chat with the AI assistant
- `/health` - Health check endpoint

## Environment Variables

- `SECRET_KEY` - Secret key for JWT token encoding (required)
- `ALGORITHM` - Algorithm for JWT (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Token expiration time (default: 30)
- `DATABASE_URL` - Database connection string (default: sqlite:///./todo_app.db)

## Database

The application uses SQLModel with SQLite as the default database. For production, consider using PostgreSQL.

## Authentication

All task-related endpoints require authentication using JWT tokens obtained through the login endpoint.

Check out the configuration reference at https://huggingface.co/docs/hub/spaces-config-reference
