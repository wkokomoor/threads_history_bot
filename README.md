Instructions for AI-generation of code:

# Overview
The goal is to use Reddit APIs to build "Karma" by interacting with a select group of subreddits. The APIs will be operated by Reddit accounts, acting as "bots". The bots will interact by writing comments on existing posts, or liking/disliking existing posts and comments. 

Once the Reddit accounts have enough Karma in Reddit, they will be used to promote a Podcast. This will be phase 2.

# Details
- Configurable to use multiple Reddit accounts, each with configurable personality traits
- Individual Reddit accounts managed in YAML files
  - allowed subreddits
  - comment writing styles
- Use open-source models from Ollama.com for comment generation
  - Llama 3.2 3B (Meta) preferred

# Architecture
- Able to be deployed easily in GCS and as cost-effective as possible
  - container-based architecture
  - Scheduled to run at specified durations during the day
- Coding languages:
  - Scripting using Python
  - Any persistant storage needs use postgreSQL
- Use UV for dependencies
- Logging of comments in persistant storage
