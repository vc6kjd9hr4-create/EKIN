# CLAUDE.md - AI Assistant Guidelines for EKIN

> This document provides context and guidelines for AI assistants working on this repository.

## Project Overview

**EKIN** is a new project repository. This document will be updated as the project develops.

**Status:** New/Empty Repository
**Last Updated:** 2026-01-26

---

## Repository Structure

```
EKIN/
├── CLAUDE.md          # This file - AI assistant guidelines
└── (project files to be added)
```

*Note: Update this section as the project structure develops.*

---

## Development Setup

### Prerequisites

*(To be defined based on project requirements)*

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd EKIN

# Install dependencies (when applicable)
# npm install / pip install -r requirements.txt / etc.
```

---

## Key Commands

*(Add common development commands here as the project develops)*

| Command | Description |
|---------|-------------|
| `git status` | Check repository status |
| `git add .` | Stage all changes |
| `git commit -m "message"` | Commit changes |

---

## Code Conventions

### General Guidelines

1. **Keep code simple and readable** - Favor clarity over cleverness
2. **Follow existing patterns** - Match the style of surrounding code
3. **Minimize changes** - Only modify what's necessary for the task
4. **Avoid over-engineering** - Don't add features beyond what's requested

### File Naming

- Use descriptive, lowercase names with hyphens for multi-word files (e.g., `user-service.ts`)
- Keep names concise but meaningful

### Documentation

- Add comments only where logic isn't self-evident
- Keep documentation up-to-date with code changes
- Update this CLAUDE.md when significant project changes occur

---

## Git Workflow

### Branch Naming

- Feature branches: `feature/<description>`
- Bug fixes: `fix/<description>`
- AI assistant branches: `claude/<session-id>`

### Commit Messages

Write clear, descriptive commit messages:
- Start with a verb (Add, Fix, Update, Remove, Refactor)
- Keep the first line under 72 characters
- Explain "why" not just "what" when the change isn't obvious

**Examples:**
```
Add user authentication module
Fix null pointer exception in data parser
Update dependencies to latest versions
Refactor database connection handling
```

### Pull Request Guidelines

1. Create focused PRs that address a single concern
2. Include a clear description of changes
3. Reference related issues when applicable
4. Ensure all tests pass before requesting review

---

## Testing

*(Add testing guidelines and commands as the project develops)*

### Running Tests

```bash
# Add test commands here
```

### Writing Tests

- Test public interfaces and edge cases
- Keep tests focused and independent
- Use descriptive test names

---

## AI Assistant Instructions

### When Working on This Repository

1. **Read before modifying** - Always read existing files before making changes
2. **Understand context** - Explore related code to understand patterns
3. **Make minimal changes** - Only change what's necessary
4. **Verify changes** - Run tests/builds when available
5. **Document updates** - Update relevant documentation

### Things to Avoid

- Don't add unnecessary features or "improvements"
- Don't refactor code unrelated to the current task
- Don't add excessive comments or documentation
- Don't introduce security vulnerabilities (XSS, SQL injection, etc.)
- Don't commit sensitive data (API keys, credentials, etc.)

### Security Considerations

- Never hardcode secrets or credentials
- Validate all user input at system boundaries
- Follow OWASP security best practices
- Review code for common vulnerabilities

---

## Architecture Notes

*(Document key architectural decisions and patterns as they develop)*

---

## Dependencies

*(List and document key dependencies as they are added)*

---

## Troubleshooting

*(Add common issues and solutions as they are discovered)*

---

## Contact & Resources

*(Add relevant links, documentation, and contact information)*

---

## Changelog

| Date | Changes |
|------|---------|
| 2026-01-26 | Initial CLAUDE.md created |

---

*This document should be updated as the project evolves. AI assistants should reference this file for context and guidelines when working on the codebase.*
