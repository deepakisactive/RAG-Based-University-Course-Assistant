# CS402 - Software Engineering
## Lecture Notes — Full Semester

### Module 1: Software Development Life Cycle (SDLC)

The Software Development Life Cycle (SDLC) is a structured process for planning, creating, testing, and deploying software systems. It provides a framework to improve software quality and development efficiency.

**SDLC Phases:**
1. **Planning**: Define scope, feasibility study, resource estimation, risk assessment
2. **Requirements Analysis**: Gather functional and non-functional requirements from stakeholders
3. **System Design**: Architecture design, database design, UI/UX design
4. **Implementation (Coding)**: Actual development using chosen programming languages
5. **Testing**: Unit, integration, system, and acceptance testing
6. **Deployment**: Release to production environment
7. **Maintenance**: Bug fixes, updates, enhancements

### Module 2: Software Development Methodologies

**Waterfall Model**
A sequential, linear development process where each phase must be completed before the next begins.
- Advantages: Clear documentation, easy to manage, well-defined milestones
- Disadvantages: Inflexible to changes, late discovery of defects, not suitable for complex projects

**Agile Methodology**
Iterative and incremental approach emphasizing flexibility, collaboration, and rapid delivery.
Core values (Agile Manifesto):
- Individuals and interactions over processes and tools
- Working software over comprehensive documentation
- Customer collaboration over contract negotiation
- Responding to change over following a plan

**Scrum Framework** (most popular Agile framework):
- **Sprint**: Time-boxed iteration (2-4 weeks)
- **Product Backlog**: Prioritized list of features
- **Sprint Backlog**: Tasks selected for current sprint
- **Daily Standup**: 15-minute daily sync meeting
- **Sprint Review**: Demo to stakeholders
- **Sprint Retrospective**: Team improvement discussion

Roles: Product Owner, Scrum Master, Development Team

**Kanban**
Visual workflow management. Uses a board with columns: To Do → In Progress → Review → Done.
Work-In-Progress (WIP) limits prevent bottlenecks.

**Extreme Programming (XP)**
Focuses on technical excellence. Practices include:
- Test-Driven Development (TDD)
- Pair Programming
- Continuous Integration
- Refactoring
- Simple Design

### Module 3: Requirements Engineering

**Functional Requirements**: What the system should do
- User login with email/password
- Generate monthly sales reports
- Send email notifications

**Non-Functional Requirements**: How the system should behave
- Performance: Response time < 2 seconds under normal load
- Scalability: Support 10,000 concurrent users
- Security: HTTPS, encrypted passwords, JWT authentication
- Availability: 99.9% uptime SLA
- Maintainability: Code coverage > 80%

**Use Case Diagrams**: UML diagrams showing actors and their interactions with the system.

**User Stories**: Short descriptions of a feature from the user's perspective.
Format: "As a [role], I want [feature] so that [benefit]"
Example: "As a student, I want to view my grades online so that I can track my academic progress."

**Acceptance Criteria**: Conditions that must be met for a user story to be considered complete.

### Module 4: Software Design Principles

**SOLID Principles:**
- **S** — Single Responsibility: A class should have only one reason to change
- **O** — Open/Closed: Open for extension, closed for modification
- **L** — Liskov Substitution: Subtypes must be substitutable for their base types
- **I** — Interface Segregation: No client should depend on methods it doesn't use
- **D** — Dependency Inversion: Depend on abstractions, not concretions

**Design Patterns** (Gang of Four):

*Creational Patterns:*
- Singleton: Ensures only one instance of a class exists
- Factory Method: Defines interface for creating objects
- Abstract Factory: Creates families of related objects
- Builder: Constructs complex objects step by step

*Structural Patterns:*
- Adapter: Converts interface of a class into another interface
- Decorator: Adds behavior to objects dynamically
- Facade: Simplified interface to a complex subsystem
- Proxy: Placeholder controlling access to another object

*Behavioral Patterns:*
- Observer: Defines one-to-many dependency between objects
- Strategy: Defines a family of algorithms, encapsulates each one
- Command: Encapsulates a request as an object
- Iterator: Provides a way to access elements sequentially

### Module 5: Testing

**Testing Levels:**
1. **Unit Testing**: Testing individual functions/methods in isolation
2. **Integration Testing**: Testing interactions between modules
3. **System Testing**: Testing the complete integrated system
4. **Acceptance Testing**: Testing against user requirements (UAT)

**Testing Types:**
- **Black-box**: Tests without knowing internal code structure
- **White-box**: Tests based on knowledge of internal code
- **Regression**: Re-testing after changes to ensure nothing broke
- **Performance**: Load testing, stress testing, spike testing
- **Security**: Penetration testing, vulnerability scanning

**Test-Driven Development (TDD):**
Red → Green → Refactor cycle:
1. Write a failing test (Red)
2. Write minimum code to pass the test (Green)
3. Refactor the code (Refactor)

**Code Coverage Metrics:**
- Statement coverage: % of statements executed
- Branch coverage: % of branches executed
- Line coverage: % of lines executed
- Target: minimum 80% coverage for production code

### Module 6: Version Control with Git

**Core Git Commands:**
```bash
git init              # Initialize repository
git clone <url>       # Clone remote repository
git add .             # Stage all changes
git commit -m "msg"   # Commit with message
git push origin main  # Push to remote
git pull              # Fetch and merge
git branch feature-x  # Create branch
git checkout feature-x # Switch branch
git merge feature-x   # Merge branch
git log --oneline     # View commit history
```

**Branching Strategies:**
- **GitFlow**: main, develop, feature/*, release/*, hotfix/* branches
- **GitHub Flow**: main + feature branches, pull requests
- **Trunk-Based Development**: All developers commit to main frequently

**Pull Requests / Code Review:**
Best practices for code review:
- Review for correctness, readability, and performance
- Comment on specific lines, not general criticism
- Approve only when satisfied, request changes otherwise
- Review should take 30-60 minutes maximum

### Course Assignments

**Assignment 1**: UML diagrams for a given system specification (Due Week 3)
**Assignment 2**: Implement a small project using Scrum methodology, submit sprint logs (Due Week 7)
**Assignment 3**: Refactor provided codebase applying SOLID principles (Due Week 11)
**Final Project**: Full-stack web application using Agile, with Git history, testing suite, and deployment (Due Week 15)

**Grading:**
- Assignments: 40%
- Midterm: 20%
- Final Project: 30%
- Participation: 10%
