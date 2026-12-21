
### Project Structure

- /Project Folder
	- /application files
	- /plan files
		- /Views (each view of your application examples:)
			- /home view
				- home.md (should explain this view in detail)
				- home.png (should visually show what you want it to look like, done in tldraw)
			- login view
				- login.md
				- login.png
			- open form
				- openform.md
				- openform.png
			- error view
				- error.md
				- error.png
			- etc...
		- MainPlanningDocument.md (answer the 8 questions in the diagram at https://kabeier.github.io/SPAs-and-Claude/)
		- StyleGuide.md (more written details on how the views should look, overall feel, color scheme, animations, user flow eg: user logs in, sees main page, can do this, that, ect. )
		- UserStories.md (one line per thing the app has to remember, database tables and relations)
- CLAUDE.md (use /init inside the Claude program, this will summarize everything built and changed so far, providing future Claude sessions with a condensed context)
  
  
### What I have in my ~/.claude   (home directory / .claude/agents AND .claude/skills)
- ~/.claude
	- /agents (ill paste in the separate markdown files)
		- frontend.md 
		- project-mapper.md
		- quality-assurance.md
	- /skills (run this installation from Kevin) `curl -fsSL https://kabeier.github.io/SPAs-and-Claude/lecture-2-building-spas/demo-kit/setup-skills.sh | bash`
