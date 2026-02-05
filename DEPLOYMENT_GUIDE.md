# Deploying Your Todo Backend to Hugging Face Spaces

Follow these steps to deploy your FastAPI todo application to Hugging Face Spaces:

## Prerequisites

1. A Hugging Face account (sign up at https://huggingface.co)
2. Git installed locally
3. Your API keys ready (if using external services like OpenAI)

## Step-by-Step Deployment Guide

### 1. Create a New Space

1. Go to https://huggingface.co/new-space
2. Choose a name for your space (e.g., "todo-backend-api")
3. Select "Docker" as the SDK
4. Set the hardware to your preference (CPU is sufficient for this application)
5. Click "Create Space"

### 2. Clone the Space Repository

```bash
git clone https://huggingface.co/spaces/[your-username]/[space-name]
cd [space-name]
```

### 3. Copy Your Files

Copy all the files from your project directory to the cloned space:

```bash
cp -r /path/to/your/backend/* .
```

### 4. Configure Environment Variables

1. Go to your Space page on Hugging Face
2. Navigate to the "Files" tab
3. Click "Duplicate" to make the space editable
4. Go to "Settings" → "Secrets"
5. Add the following secrets:
   - `SECRET_KEY`: Generate a secure random key
   - `OPENAI_API_KEY`: If your AI agent uses OpenAI (optional)

### 5. Commit and Push

```bash
git add .
git commit -m "Initial deployment of todo backend"
git push origin main
```

### 6. Monitor the Build

1. Go to your Space page
2. Watch the "Logs" tab to see the build process
3. Wait for the build to complete successfully

### 7. Access Your API

Once deployed, your API will be accessible at:
`https://[your-username]-[space-name].hf.space`

## API Documentation

After deployment, visit `https://[your-username]-[space-name].hf.space/docs` for the interactive API documentation.

## Troubleshooting

### Common Issues:

1. **Build failures**: Check the logs in the "Files" tab for error messages
2. **Database issues**: SQLite is used by default, which works for read-heavy apps but might have issues with concurrent writes
3. **Environment variables**: Make sure all required secrets are set in the Space settings

### Performance Considerations:

- Hugging Face Spaces have cold starts - the first request after inactivity may be slow
- For production use, consider migrating to PostgreSQL
- SQLite database is ephemeral in Spaces - consider alternative storage for production

## Updating Your Space

To update your Space after making changes:

```bash
# Make your changes locally
git add .
git commit -m "Description of changes"
git push origin main
```

The Space will rebuild automatically after you push changes.

## Security Notes

- Never commit actual API keys to the repository
- Use Space Secrets for sensitive information
- The CORS middleware currently allows all origins - update for production use