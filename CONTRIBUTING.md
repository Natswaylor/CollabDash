# Contributing Guide

## Getting Started

1. Fork the repository
2. Clone your fork
3. Create a feature branch (`git checkout -b feature/amazing-feature`)
4. Follow the development setup in [DEPLOYMENT.md](DEPLOYMENT.md)

## Development Workflow

### Before You Start
- Check existing issues and PRs
- Open an issue for new features (discussion first)
- Follow the coding standards

### Code Standards

#### TypeScript/JavaScript
- Use TypeScript for all new code
- ESLint configuration provided
- Format with Prettier
- Follow camelCase for variables/functions
- Use PascalCase for classes/components

```bash
# Lint
npm run lint

# Format
npm run format
```

#### Python
- Follow PEP 8 style guide
- Use type hints for functions
- Docstrings for modules/functions
- Format with Black

```bash
black ai-service/
flake8 ai-service/
```

#### React Components
- Functional components with hooks
- TypeScript interfaces for props
- Descriptive component names
- Use Zustand for global state

```typescript
// Good
interface DashboardProps {
  id: string;
  name: string;
  onUpdate: (dashboard: Dashboard) => void;
}

export const DashboardCard: React.FC<DashboardProps> = ({ id, name, onUpdate }) => {
  return <div>{name}</div>;
};
```

#### API Endpoints
- RESTful conventions
- Consistent error responses
- Input validation
- Clear error messages

```typescript
// Good
app.post('/api/dashboards', authenticateToken, async (req, res) => {
  try {
    const { name, description } = req.body;
    if (!name) {
      return res.status(400).json({ error: 'Name is required' });
    }
    // ... implementation
  } catch (error) {
    res.status(500).json({ error: 'Internal server error' });
  }
});
```

## Testing

### Unit Tests
```bash
# Backend
cd backend
npm test

# Frontend
cd frontend
npm test

# AI Service
cd ai-service
pytest
```

### Integration Tests
```bash
# Run with Docker Compose
docker-compose -f docker/docker-compose.test.yml up
```

## Git Workflow

### Commit Messages
```
feat: Add new feature
fix: Fix bug
docs: Update documentation
style: Code style changes
refactor: Code refactoring
test: Add/update tests
chore: Maintenance tasks
```

Example:
```
feat: Add real-time collaboration for comments

- Implement WebSocket event for comment addition
- Update UI to show new comments live
- Add database migration for comment timestamps
```

### Pull Request Process
1. Update documentation
2. Add tests for changes
3. Ensure all tests pass
4. Update CHANGELOG.md
5. Write clear PR description
6. Request review from maintainers

## Bug Reports

Include:
- Clear description of the issue
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment details (OS, Node/Python version)
- Error messages/logs

## Feature Requests

Include:
- Clear use case
- Why it's needed
- Proposed implementation (if you have ideas)
- Related issues/features

## Documentation

### README Updates
- Update if changing user-facing features
- Add examples for new functionality
- Keep format consistent

### API Documentation
- Document new endpoints in [API_EXAMPLES.md](API_EXAMPLES.md)
- Include request/response examples
- Document error cases

### Code Comments
- Comment complex logic
- Explain "why", not "what"
- Update comments when changing code

```typescript
// Good: Explains why
// Use isolation forest because it handles high-dimensional data well
// and doesn't require distance metrics
const anomalyDetector = new IsolationForest({ contamination: 0.1 });

// Bad: Obvious from code
// Create isolation forest
const anomalyDetector = new IsolationForest({ contamination: 0.1 });
```

## Performance Considerations

### Frontend
- Avoid unnecessary re-renders (use useMemo)
- Lazy load components
- Optimize images
- Monitor bundle size

### Backend
- Index frequently queried columns
- Use connection pooling
- Cache results in Redis
- Optimize database queries

### AI Service
- Use vectorization (NumPy)
- Cache model results
- Handle large datasets efficiently

## Security Considerations

- Never commit secrets (.env files)
- Validate all inputs
- Use parameterized queries
- Check for XSS vulnerabilities
- Implement CSRF protection
- Use HTTPS
- Sanitize file uploads

## Performance Profiling

### Backend
```bash
# Node.js profiling
node --inspect backend/dist/index.js

# Use Chrome DevTools: chrome://inspect
```

### Frontend
```bash
# React DevTools
# Install browser extension

# Performance monitoring
npm run build -- --analyze
```

### Python
```bash
# cProfile
python -m cProfile -s cumulative ai-service/main.py

# Memory profiling
pip install memory-profiler
python -m memory_profiler ai-service/main.py
```

## Database Migrations

For schema changes:

1. Create migration file in `backend/scripts/`
2. Update `scripts/migrate.js`
3. Test migration locally
4. Document the change
5. Include migration script in PR

Example:
```sql
-- Add new column to dashboards
ALTER TABLE dashboards ADD COLUMN tags TEXT[];
CREATE INDEX idx_dashboards_tags ON dashboards USING GIN(tags);
```

## Release Process

1. Update version in `package.json` (backend, frontend)
2. Update `setup.py` version (ai-service)
3. Update CHANGELOG.md
4. Create git tag
5. GitHub Actions builds and pushes Docker images
6. Create GitHub Release

## Code Review Process

### What Reviewers Look For
- Code quality and standards
- Test coverage
- Documentation updates
- Performance implications
- Security concerns
- Breaking changes

### Tips for Getting Reviews
- Keep PRs focused (one feature per PR)
- Write clear descriptions
- Link related issues
- Respond to feedback promptly

## Community

- Be respectful and inclusive
- Help others learn
- Share knowledge
- Provide constructive feedback

## Questions?

- Open a discussion in GitHub Issues
- Check existing documentation
- Ask in comments on related issues

Thank you for contributing! 🙏
