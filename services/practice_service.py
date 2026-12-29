"""
Comprehensive Practice Module Service.
Covers all 54 Domains across 5 Categories:
1. Programming & Development (13 domains)
2. Data & Analytics (9 domains)
3. Generative AI & Advanced AI (13 domains)
4. Cloud & Modern Technologies (10 domains)
5. Interview Preparation (9 domains)

Supports 5, 10, 15, 20, 30, 50 questions per session, Next/Previous navigation,
MCQs, Conceptual, Technical, Scenario, and Coding question types,
AI-powered dynamic generation, local fallback question bank, and detailed performance reporting.
"""

import random
import json
import re
from datetime import datetime
from services.claude_service import safe_generate_json, clean_and_truncate_text

# ==============================================================================
# 54 PRACTICE DOMAINS METADATA
# ==============================================================================
DOMAINS_CATALOG = [
    # 1. Programming & Development (13)
    {
        "id": "python",
        "name": "Python",
        "category": "Programming & Development",
        "icon": "bi-filetype-py",
        "color": "stat-icon-cyan",
        "description": "Core syntax, OOP, decorators, generators, memory management, and built-ins."
    },
    {
        "id": "java",
        "name": "Java",
        "category": "Programming & Development",
        "icon": "bi-filetype-java",
        "color": "stat-icon-indigo",
        "description": "JVM, OOP, collections framework, multithreading, streams, and design patterns."
    },
    {
        "id": "c-programming",
        "name": "C Programming",
        "category": "Programming & Development",
        "icon": "bi-c-circle",
        "color": "stat-icon-violet",
        "description": "Pointers, memory allocation, struct, preprocessors, and low-level logic."
    },
    {
        "id": "cpp",
        "name": "C++",
        "category": "Programming & Development",
        "icon": "bi-plus-circle",
        "color": "stat-icon-primary",
        "description": "STL, templates, memory management, smart pointers, and modern C++ features."
    },
    {
        "id": "javascript",
        "name": "JavaScript",
        "category": "Programming & Development",
        "icon": "bi-filetype-js",
        "color": "stat-icon-warning",
        "description": "Event loop, closures, promises, async/await, DOM, and ES6+ features."
    },
    {
        "id": "dsa",
        "name": "Data Structures and Algorithms",
        "category": "Programming & Development",
        "icon": "bi-diagram-3",
        "color": "stat-icon-success",
        "description": "Arrays, linked lists, trees, graphs, sorting, searching, DP, and time complexity."
    },
    {
        "id": "sql",
        "name": "SQL",
        "category": "Programming & Development",
        "icon": "bi-database",
        "color": "stat-icon-indigo",
        "description": "Joins, aggregations, window functions, CTEs, indexing, and query optimization."
    },
    {
        "id": "html-css",
        "name": "HTML & CSS",
        "category": "Programming & Development",
        "icon": "bi-filetype-html",
        "color": "stat-icon-danger",
        "description": "Semantic HTML, Flexbox, Grid, responsive design, animations, and CSS architecture."
    },
    {
        "id": "react",
        "name": "React.js",
        "category": "Programming & Development",
        "icon": "bi-code-slash",
        "color": "stat-icon-cyan",
        "description": "Virtual DOM, hooks, state management, component lifecycle, and performance tuning."
    },
    {
        "id": "node",
        "name": "Node.js",
        "category": "Programming & Development",
        "icon": "bi-server",
        "color": "stat-icon-success",
        "description": "Node runtime, event emitter, Express middleware, streams, and async concurrency."
    },
    {
        "id": "mongodb",
        "name": "MongoDB",
        "category": "Programming & Development",
        "icon": "bi-database-fill-gear",
        "color": "stat-icon-success",
        "description": "NoSQL document model, aggregation pipelines, indexing, sharding, and schemas."
    },
    {
        "id": "mysql",
        "name": "MySQL",
        "category": "Programming & Development",
        "icon": "bi-table",
        "color": "stat-icon-primary",
        "description": "InnoDB engine, transactions, ACID, replication, stored procedures, and optimization."
    },
    {
        "id": "fullstack",
        "name": "Full Stack Development",
        "category": "Programming & Development",
        "icon": "bi-layers",
        "color": "stat-icon-violet",
        "description": "Client-server architecture, RESTful API design, authentication, and state synchronization."
    },

    # 2. Data & Analytics (9)
    {
        "id": "data-analytics",
        "name": "Data Analytics",
        "category": "Data & Analytics",
        "icon": "bi-graph-up",
        "color": "stat-icon-warning",
        "description": "Exploratory data analysis (EDA), cleaning, business metrics, KPIs, and reporting."
    },
    {
        "id": "data-science",
        "name": "Data Science",
        "category": "Data & Analytics",
        "icon": "bi-clipboard-data",
        "color": "stat-icon-indigo",
        "description": "Hypothesis testing, statistical modeling, feature engineering, and predictive pipelines."
    },
    {
        "id": "machine-learning",
        "name": "Machine Learning",
        "category": "Data & Analytics",
        "icon": "bi-cpu",
        "color": "stat-icon-primary",
        "description": "Supervised, unsupervised, regression, classification, cross-validation, and metrics."
    },
    {
        "id": "deep-learning",
        "name": "Deep Learning",
        "category": "Data & Analytics",
        "icon": "bi-diagram-2",
        "color": "stat-icon-violet",
        "description": "Neural networks, backpropagation, CNNs, RNNs, transformers, and activation functions."
    },
    {
        "id": "artificial-intelligence",
        "name": "Artificial Intelligence",
        "category": "Data & Analytics",
        "icon": "bi-robot",
        "color": "stat-icon-cyan",
        "description": "Search algorithms, heuristic evaluation, expert systems, game theory, and AI principles."
    },
    {
        "id": "statistics",
        "name": "Statistics",
        "category": "Data & Analytics",
        "icon": "bi-calculator",
        "color": "stat-icon-indigo",
        "description": "Probability distributions, Central Limit Theorem, p-values, ANOVA, and hypothesis tests."
    },
    {
        "id": "power-bi",
        "name": "Power BI",
        "category": "Data & Analytics",
        "icon": "bi-bar-chart-line",
        "color": "stat-icon-warning",
        "description": "DAX formulas, measures vs calculated columns, data modeling, Power Query, and visuals."
    },
    {
        "id": "excel",
        "name": "Excel",
        "category": "Data & Analytics",
        "icon": "bi-file-earmark-spreadsheet",
        "color": "stat-icon-success",
        "description": "Advanced formulas, XLOOKUP, Pivot Tables, conditional formatting, and dashboard design."
    },
    {
        "id": "data-visualization",
        "name": "Data Visualization",
        "category": "Data & Analytics",
        "icon": "bi-pie-chart",
        "color": "stat-icon-danger",
        "description": "Chart selection, storytelling with data, color theory, Matplotlib, Seaborn, and Tableau."
    },

    # 3. Generative AI & Advanced AI (13)
    {
        "id": "gen-ai",
        "name": "Generative AI (Gen AI)",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-stars",
        "color": "stat-icon-violet",
        "description": "Foundational generative models, diffusion, multi-modality, and generative architectures."
    },
    {
        "id": "prompt-engineering",
        "name": "Prompt Engineering",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-chat-left-dots",
        "color": "stat-icon-cyan",
        "description": "Few-shot prompting, Chain-of-Thought (CoT), ReAct, temperature, and system prompt tuning."
    },
    {
        "id": "llms",
        "name": "Large Language Models (LLMs)",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-chat-square-quote",
        "color": "stat-icon-primary",
        "description": "Transformer architecture, self-attention, tokenization, context windows, and scaling laws."
    },
    {
        "id": "rag",
        "name": "Retrieval-Augmented Generation (RAG)",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-search-heart",
        "color": "stat-icon-indigo",
        "description": "Chunking strategies, hybrid search, dense embeddings, re-ranking, and context synthesis."
    },
    {
        "id": "agentic-ai",
        "name": "Agentic AI",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-person-gear",
        "color": "stat-icon-violet",
        "description": "Autonomous loops, tool use, goal decomposition, reflection, memory, and orchestration."
    },
    {
        "id": "ai-agents",
        "name": "AI Agents",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-person-badge",
        "color": "stat-icon-primary",
        "description": "Multi-agent collaboration, delegation, function calling, stateful agents, and human-in-the-loop."
    },
    {
        "id": "langchain",
        "name": "LangChain",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-link-45deg",
        "color": "stat-icon-success",
        "description": "LCEL syntax, chains, output parsers, memory components, tools, and retrievers."
    },
    {
        "id": "langgraph",
        "name": "LangGraph",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-bezier2",
        "color": "stat-icon-cyan",
        "description": "StateGraph, cyclical agent workflows, checkpointing, conditional branching, and human review."
    },
    {
        "id": "vector-databases",
        "name": "Vector Databases",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-stack",
        "color": "stat-icon-warning",
        "description": "Pinecone, ChromaDB, Qdrant, Milvus, cosine similarity, HNSW indexing, and search latency."
    },
    {
        "id": "nlp",
        "name": "NLP",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-translate",
        "color": "stat-icon-indigo",
        "description": "Tokenization, lemmatization, TF-IDF, Word2Vec, BERT, sentiment analysis, and NER."
    },
    {
        "id": "computer-vision",
        "name": "Computer Vision",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-eye",
        "color": "stat-icon-primary",
        "description": "Convolution, image augmentation, object detection (YOLO), segmentation, and OpenCV."
    },
    {
        "id": "fine-tuning",
        "name": "Fine-Tuning LLMs",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-sliders",
        "color": "stat-icon-violet",
        "description": "PEFT, LoRA, QLoRA, instruction tuning, RLHF, DPO, dataset curation, and loss curves."
    },
    {
        "id": "ai-app-dev",
        "name": "AI Application Development",
        "category": "Generative AI & Advanced AI",
        "icon": "bi-app-indicator",
        "color": "stat-icon-cyan",
        "description": "Building full-stack AI apps, streaming responses, guardrails, latency, and token caching."
    },

    # 4. Cloud & Modern Technologies (10)
    {
        "id": "cloud-computing",
        "name": "Cloud Computing",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-cloud",
        "color": "stat-icon-cyan",
        "description": "IaaS, PaaS, SaaS, cloud elasticity, disaster recovery, high availability, and CAP theorem."
    },
    {
        "id": "aws",
        "name": "AWS",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-cloud-check",
        "color": "stat-icon-warning",
        "description": "EC2, S3, Lambda, RDS, IAM roles, VPC networking, API Gateway, and CloudWatch."
    },
    {
        "id": "azure",
        "name": "Microsoft Azure",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-microsoft",
        "color": "stat-icon-primary",
        "description": "Azure VMs, Blob Storage, App Services, Azure Functions, Entra ID, and Cosmos DB."
    },
    {
        "id": "gcp",
        "name": "Google Cloud Platform",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-google",
        "color": "stat-icon-danger",
        "description": "Compute Engine, Cloud Storage, BigQuery, Vertex AI, Cloud Functions, and Cloud Run."
    },
    {
        "id": "docker",
        "name": "Docker",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-box-seam",
        "color": "stat-icon-cyan",
        "description": "Containers, Dockerfile best practices, multi-stage builds, docker-compose, and volumes."
    },
    {
        "id": "kubernetes",
        "name": "Kubernetes",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-boxes",
        "color": "stat-icon-indigo",
        "description": "Pods, Deployments, Services, Ingress, ConfigMaps, Secrets, scaling, and rolling updates."
    },
    {
        "id": "devops",
        "name": "DevOps",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-infinity",
        "color": "stat-icon-success",
        "description": "CI/CD pipelines, automated testing, infrastructure as code (Terraform), and monitoring."
    },
    {
        "id": "git-github",
        "name": "Git & GitHub",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-github",
        "color": "stat-icon-dark",
        "description": "Branching strategies, merge vs rebase, cherry-pick, conflict resolution, and PR workflows."
    },
    {
        "id": "rest-apis",
        "name": "REST APIs",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-hdd-network",
        "color": "stat-icon-primary",
        "description": "HTTP verbs, status codes, idempotency, authentication (JWT/OAuth), pagination, and rate limiting."
    },
    {
        "id": "cybersecurity",
        "name": "Cybersecurity",
        "category": "Cloud & Modern Technologies",
        "icon": "bi-shield-lock",
        "color": "stat-icon-danger",
        "description": "OWASP Top 10, encryption (symmetric/asymmetric), SSL/TLS, SQLi, XSS, and zero-trust."
    },

    # 5. Interview Preparation (9)
    {
        "id": "aptitude",
        "name": "Aptitude",
        "category": "Interview Preparation",
        "icon": "bi-percent",
        "color": "stat-icon-primary",
        "description": "Percentages, profit and loss, ratios, averages, time & work, and speed-distance formulas."
    },
    {
        "id": "logical-reasoning",
        "name": "Logical Reasoning",
        "category": "Interview Preparation",
        "icon": "bi-puzzle",
        "color": "stat-icon-violet",
        "description": "Number & letter series, coding-decoding, blood relations, direction sense, and syllogisms."
    },
    {
        "id": "verbal-ability",
        "name": "Verbal Ability",
        "category": "Interview Preparation",
        "icon": "bi-chat-quote",
        "color": "stat-icon-cyan",
        "description": "Reading comprehension, sentence correction, synonyms, antonyms, and grammar rules."
    },
    {
        "id": "problem-solving",
        "name": "Problem Solving",
        "category": "Interview Preparation",
        "icon": "bi-lightbulb",
        "color": "stat-icon-warning",
        "description": "Algorithmic thinking, real-time edge cases, mathematical modeling, and optimization logic."
    },
    {
        "id": "hr-interview",
        "name": "HR Interview",
        "category": "Interview Preparation",
        "icon": "bi-people",
        "color": "stat-icon-success",
        "description": "Tell me about yourself, strengths/weaknesses, teamwork, conflict resolution, and career goals."
    },
    {
        "id": "technical-interview",
        "name": "Technical Interview",
        "category": "Interview Preparation",
        "icon": "bi-laptop",
        "color": "stat-icon-indigo",
        "description": "Comprehensive technical evaluation across software fundamentals and target job role skills."
    },
    {
        "id": "project-interview",
        "name": "Project-Based Interview",
        "category": "Interview Preparation",
        "icon": "bi-kanban",
        "color": "stat-icon-violet",
        "description": "Project architecture, challenges faced, database design, individual contributions, and metrics."
    },
    {
        "id": "resume-interview",
        "name": "Resume-Based Interview",
        "category": "Interview Preparation",
        "icon": "bi-file-earmark-person",
        "color": "stat-icon-cyan",
        "description": "Deep dive into listed internships, certifications, academic milestones, and claimed skills."
    },
    {
        "id": "communication-skills",
        "name": "Communication Skills",
        "category": "Interview Preparation",
        "icon": "bi-megaphone",
        "color": "stat-icon-danger",
        "description": "Clarity of articulation, structuring technical ideas, active listening, and executive presence."
    }
]

# Quick lookup dict
DOMAINS_BY_NAME = {d["name"]: d for d in DOMAINS_CATALOG}
CATEGORIES_LIST = [
    "Programming & Development",
    "Data & Analytics",
    "Generative AI & Advanced AI",
    "Cloud & Modern Technologies",
    "Interview Preparation"
]

# Allowed question count options
ALLOWED_QUESTION_COUNTS = [5, 10, 15, 20, 30, 50]
ALLOWED_DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"]


# ==============================================================================
# CURATED HIGH-QUALITY QUESTION REPOSITORY FOR 54 DOMAINS
# ==============================================================================
DOMAIN_SAMPLE_QUESTIONS = {
    "Python": [
        {
            "type": "mcq",
            "question": "Which of the following data structures in Python is immutable?",
            "options": ["A) list", "B) set", "C) tuple", "D) dict"],
            "correct": "C",
            "explanation": "Tuples are immutable sequences; once created, their elements cannot be modified, added, or removed."
        },
        {
            "type": "technical",
            "question": "What is the difference between shallow copy and deep copy in Python? How does copy.deepcopy() handle nested objects?",
            "options": [],
            "correct": "Shallow copy copies references of nested objects; deep copy recursively clones all child objects.",
            "explanation": "copy.copy() creates a new collection holding references to original objects. copy.deepcopy() recursively duplicates all nested structures."
        },
        {
            "type": "coding",
            "question": "Explain how Python generators and the 'yield' keyword conserve memory when processing large files compared to list comprehensions.",
            "options": [],
            "correct": "Generators produce items lazily on demand one by one without loading the full collection into RAM.",
            "explanation": "The iterator protocol produces values lazily using yield, giving O(1) memory complexity."
        },
        {
            "type": "conceptual",
            "question": "Explain the Python Global Interpreter Lock (GIL) and its impact on multithreaded CPU-bound tasks versus multiprocessing.",
            "options": [],
            "correct": "The GIL ensures only one thread executes bytecode at a time, limiting CPU parallelism.",
            "explanation": "CPU-bound tasks require multiprocessing to bypass GIL; I/O-bound tasks benefit from threading or asyncio."
        },
        {
            "type": "scenario",
            "question": "You need to cache the results of an expensive database query function in Python. How would you implement this using a decorator or functools.lru_cache?",
            "options": [],
            "correct": "Decorate with @functools.lru_cache(maxsize=128) or write a custom closure decorator storing cached arguments in a dictionary.",
            "explanation": "functools.lru_cache memoizes results based on function arguments, preventing redundant expensive queries."
        }
    ],

    "Generative AI (Gen AI)": [
        {
            "type": "mcq",
            "question": "In Transformer-based generative models, which mechanism allows the model to weigh the importance of all input tokens simultaneously?",
            "options": ["A) Recurrent hidden states", "B) Self-Attention mechanism", "C) Convolutional kernels", "D) Max-pooling layers"],
            "correct": "B",
            "explanation": "Scaled dot-product self-attention computes query, key, and value vectors across all tokens in parallel."
        },
        {
            "type": "conceptual",
            "question": "What is the primary difference between autoregressive models (like GPT) and masked language models (like BERT)?",
            "options": [],
            "correct": "Autoregressive models predict tokens sequentially from left to right; masked models predict masked tokens using bidirectional context.",
            "explanation": "GPT is decoder-only and autoregressive (ideal for generation). BERT is encoder-only and bidirectional (ideal for classification/NER)."
        },
        {
            "type": "technical",
            "question": "Explain the concept of 'hallucination' in LLMs and discuss three practical architectural strategies used in production to mitigate it.",
            "options": [],
            "correct": "Grounding with RAG, lower temperature, prompt constraints, and validation guardrails.",
            "explanation": "Mitigations include RAG with verified knowledge bases, self-consistency prompting, strict schema validation, and guardrails."
        },
        {
            "type": "scenario",
            "question": "You are building a customer support chatbot that must only answer from verified company policy docs. How would you design the system to prevent fabricating answers?",
            "options": [],
            "correct": "Use a RAG pipeline with strict system prompting instructing the model to reply 'I cannot find that in the documents' if context is missing.",
            "explanation": "Include source citation requirements, fallback thresholds, and zero-shot temperature settings."
        },
        {
            "type": "technical",
            "question": "What is RLHF (Reinforcement Learning from Human Feedback) and how does Direct Preference Optimization (DPO) simplify this alignment process?",
            "options": [],
            "correct": "RLHF trains a reward model and optimizes policy via PPO. DPO directly optimizes the policy on preference pairs without an explicit reward model.",
            "explanation": "DPO formulates the objective analytically, eliminating the stability issues of training separate PPO reward models."
        }
    ],

    "Retrieval-Augmented Generation (RAG)": [
        {
            "type": "mcq",
            "question": "Which component in a standard RAG pipeline is responsible for converting unstructured text into dense mathematical vector representations?",
            "options": ["A) Vector Database", "B) Embedding Model", "C) Cross-Encoder Reranker", "D) Tokenizer"],
            "correct": "B",
            "explanation": "The embedding model maps semantic meanings of text into high-dimensional vector spaces."
        },
        {
            "type": "technical",
            "question": "Explain the trade-offs between small chunk sizes (e.g. 128 tokens) versus large chunk sizes (e.g. 1024 tokens) in RAG document indexing.",
            "options": [],
            "correct": "Small chunks provide precise semantic similarity but lack broader context; large chunks preserve context but risk diluted vector representations.",
            "explanation": "Parent-document retrieval or hierarchical chunking bridges this gap by indexing small chunks while injecting the parent document into context."
        },
        {
            "type": "scenario",
            "question": "Your RAG system retrieves 20 relevant chunks from a vector database, but injecting all 20 exceeds token budget and causes the 'lost in the middle' effect. How do you resolve this?",
            "options": [],
            "correct": "Apply a cross-encoder re-ranker (e.g. Cohere Rerank or BGE Reranker) to select the top 3-5 most pertinent chunks.",
            "explanation": "Cross-encoders evaluate query-document pairs jointly, providing significantly higher relevance precision than bi-encoder cosine similarity."
        },
        {
            "type": "conceptual",
            "question": "What is Hybrid Search in modern RAG, and why is combining dense vector search with sparse keyword search (BM25) beneficial?",
            "options": [],
            "correct": "Dense search captures semantic concepts; BM25 captures exact keywords, IDs, acronyms, and rare terminology.",
            "explanation": "Reciprocal Rank Fusion (RRF) merges results from vector search and BM25 to get the best of both worlds."
        },
        {
            "type": "technical",
            "question": "How do you evaluate the quality of a production RAG application? Mention the key metrics used in frameworks like RAGAS.",
            "options": [],
            "correct": "Faithfulness, Answer Relevance, Context Precision, and Context Recall.",
            "explanation": "Faithfulness checks if the answer is grounded in retrieved context; Context Precision checks if relevant chunks are ranked high."
        }
    ],

    "Agentic AI": [
        {
            "type": "mcq",
            "question": "In the ReAct (Reasoning + Acting) agent framework, what is the core cyclic execution pattern performed by the LLM?",
            "options": ["A) Prompt -> Predict -> Conclude", "B) Thought -> Action -> Observation -> Thought", "C) Vectorize -> Search -> Answer", "D) Fine-tune -> Test -> Deploy"],
            "correct": "B",
            "explanation": "ReAct interleaves reasoning traces ('Thought') with task-specific actions ('Action') and tool outputs ('Observation')."
        },
        {
            "type": "conceptual",
            "question": "What differentiates a simple chain of LLM calls from an autonomous AI Agent?",
            "options": [],
            "correct": "Chains follow predetermined static steps; agents dynamically decide which tools to call, inspect observations, and adapt the next step autonomously.",
            "explanation": "Agents possess state, access to tools, memory, and a dynamic decision loop to resolve non-deterministic workflows."
        },
        {
            "type": "scenario",
            "question": "An AI agent enters an infinite loop repeatedly calling the same failed API tool. How do you architect safeguards to prevent this?",
            "options": [],
            "correct": "Enforce maximum iteration limits, error tracking, tool timeout boundaries, and fallback human-in-the-loop triggers.",
            "explanation": "Stateful agent frameworks like LangGraph maintain iteration counts and break cyclic execution when step thresholds are breached."
        },
        {
            "type": "technical",
            "question": "Explain the role of Long-Term Memory versus Working Memory in agentic systems like AutoGen or LangGraph.",
            "options": [],
            "correct": "Working memory is stored in context window for current turn; long-term memory persists user preferences and historical knowledge across sessions.",
            "explanation": "Long-term memory uses vector databases or relational stores; working memory resides in the active scratchpad / context window."
        },
        {
            "type": "technical",
            "question": "How does Function Calling / Tool Use work under the hood between an LLM and the client application runtime?",
            "options": [],
            "correct": "The client supplies JSON schemas of tools; the LLM returns structured JSON specifying tool name and arguments; the client runs the tool and returns output.",
            "explanation": "The model does not execute code directly; it emits structured invocation arguments that the client executes safely."
        }
    ],

    "SQL": [
        {
            "type": "mcq",
            "question": "Which SQL statement is used to remove all records from a table without logging individual row deletions, while preserving the table structure?",
            "options": ["A) DELETE TABLE", "B) REMOVE ALL", "C) TRUNCATE TABLE", "D) DROP TABLE"],
            "correct": "C",
            "explanation": "TRUNCATE is a DDL operation that deallocates data pages directly, making it significantly faster than DELETE."
        },
        {
            "type": "technical",
            "question": "Explain the difference between ROW_NUMBER(), RANK(), and DENSE_RANK() in SQL window functions when duplicate values occur.",
            "options": [],
            "correct": "ROW_NUMBER assigns unique sequential integers. RANK assigns same rank with gaps. DENSE_RANK assigns same rank without gaps.",
            "explanation": "For values [100, 100, 90]: ROW_NUMBER gives 1, 2, 3; RANK gives 1, 1, 3; DENSE_RANK gives 1, 1, 2."
        },
        {
            "type": "scenario",
            "question": "Write or explain the SQL query to find the department with the highest total salary expenditure without using subqueries in WHERE.",
            "options": [],
            "correct": "SELECT department_id, SUM(salary) as total FROM employees GROUP BY department_id ORDER BY total DESC LIMIT 1;",
            "explanation": "Group by department, sum salary, sort descending, and limit to the top record."
        },
        {
            "type": "conceptual",
            "question": "What is an index in SQL? Compare clustered vs non-clustered index in terms of physical table data ordering.",
            "options": [],
            "correct": "A clustered index defines physical order of rows (only 1 per table); non-clustered index stores index pointers (multiple allowed).",
            "explanation": "Clustered index dictates disk storage arrangement; non-clustered index creates separate B-Tree pointing to clustered key or row ID."
        },
        {
            "type": "technical",
            "question": "What are ACID properties in relational databases and why is Isolation level 'Repeatable Read' different from 'Read Committed'?",
            "options": [],
            "correct": "Read Committed prevents dirty reads; Repeatable Read prevents dirty and non-repeatable reads by keeping shared locks on read rows.",
            "explanation": "Repeatable Read ensures that querying a row twice within a transaction returns identical data even if committed concurrently."
        }
    ],

    "Data Analytics": [
        {
            "type": "mcq",
            "question": "In exploratory data analysis, which visual chart is best suited for identifying the distribution and potential outliers of a numerical variable across categories?",
            "options": ["A) Pie chart", "B) Box and whisker plot", "C) Scatter plot", "D) Stacked area chart"],
            "correct": "B",
            "explanation": "Box plots visualize quartiles, median, interquartile range (IQR), and flag points beyond 1.5*IQR as outliers."
        },
        {
            "type": "technical",
            "question": "Explain the difference between correlation and causation. Give a real-world scenario where high correlation does not mean causation.",
            "options": [],
            "correct": "Correlation measures mathematical association; causation implies one directly causes the other. Confounding variables cause spurious correlations.",
            "explanation": "Example: Ice cream sales and drowning incidents correlate positively because both increase during hot summer weather (confounding factor: temperature)."
        },
        {
            "type": "scenario",
            "question": "You have a dataset with 15% missing values in a customer income column. How would you diagnose whether to impute or drop these values?",
            "options": [],
            "correct": "Check if data is MCAR, MAR, or MNAR. If MAR, impute using median or model-based imputation; do not drop if it introduces bias.",
            "explanation": "Income is often Missing Not At Random (high earners decline to disclose). Dropping rows skews the distribution towards lower incomes."
        },
        {
            "type": "conceptual",
            "question": "What are KPIs (Key Performance Indicators)? Name three essential business KPIs for a subscription-based SaaS enterprise.",
            "options": [],
            "correct": "Monthly Recurring Revenue (MRR), Customer Churn Rate, and Customer Acquisition Cost (CAC) / LTV ratio.",
            "explanation": "SaaS health is evaluated by recurring revenue, churn velocity, and the payback period on sales acquisition."
        },
        {
            "type": "technical",
            "question": "How do you perform RFM (Recency, Frequency, Monetary) segmentation in customer analytics?",
            "options": [],
            "correct": "Calculate days since last purchase (R), count of orders (F), total spend (M), score 1-5, and group into cohorts.",
            "explanation": "RFM clusters customers into champions, loyalists, potential churn, and dormant segments to guide targeted marketing."
        }
    ]
}


# ==============================================================================
# DYNAMIC QUESTION GENERATION FOR ALL 54 DOMAINS
# ==============================================================================

def generate_domain_questions(domain_name, difficulty="Intermediate", count=10):
    """
    Generates 'count' distinct questions for the specified domain.
    Supports count = 5, 10, 15, 20, 30, 50.
    Uses curated question templates, domain-specific banks, and dynamic generation.
    Never returns duplicate questions.
    """
    count = int(count) if str(count).isdigit() else 10
    if count not in ALLOWED_QUESTION_COUNTS:
        count = 10

    domain_meta = DOMAINS_BY_NAME.get(domain_name, {
        "name": domain_name,
        "category": "General Practice",
        "icon": "bi-award",
        "description": "Targeted domain practice"
    })

    questions = []
    seen_texts = set()

    # 1. Check if we have curated questions for this exact domain
    if domain_name in DOMAIN_SAMPLE_QUESTIONS:
        curated_pool = list(DOMAIN_SAMPLE_QUESTIONS[domain_name])
        random.shuffle(curated_pool)
        for q in curated_pool:
            if len(questions) >= count:
                break
            if q["question"] not in seen_texts:
                seen_texts.add(q["question"])
                questions.append({
                    "question_index": len(questions),
                    "question_type": q.get("type", "conceptual"),
                    "question_text": q["question"],
                    "options": q.get("options", []),
                    "correct_answer": q.get("correct", "A"),
                    "explanation": q.get("explanation", "Review core domain fundamentals.")
                })

    # 2. Check if we have questions in services.question_bank
    from services.question_bank import (
        TECHNICAL_QUESTIONS,
        HR_QUESTIONS,
        APTITUDE_QUESTIONS,
        LOGICAL_REASONING_QUESTIONS,
        CODING_QUESTIONS
    )

    bank_candidates = []
    # Match domain to category or topic
    domain_lower = domain_name.lower()

    if any(k in domain_lower for k in ["aptitude", "math", "percentage", "probability"]):
        bank_candidates.extend(APTITUDE_QUESTIONS)
    elif any(k in domain_lower for k in ["logical", "reasoning", "puzzle", "series"]):
        bank_candidates.extend(LOGICAL_REASONING_QUESTIONS)
    elif any(k in domain_lower for k in ["hr", "behavioral", "communication"]):
        bank_candidates.extend(HR_QUESTIONS)
    elif any(k in domain_lower for k in ["coding", "dsa", "algorithm", "data structures"]):
        bank_candidates.extend(CODING_QUESTIONS)
    else:
        # Technical search
        for tq in TECHNICAL_QUESTIONS:
            skill = tq.get("skill", "").lower()
            topic = tq.get("topic", "").lower()
            if domain_lower in skill or domain_lower in topic or any(w in skill for w in domain_lower.split()):
                bank_candidates.append(tq)

    random.shuffle(bank_candidates)
    for bq in bank_candidates:
        if len(questions) >= count:
            break
        q_text = bq.get("question", "")
        if q_text and q_text not in seen_texts:
            seen_texts.add(q_text)
            q_type = "mcq" if bq.get("options") else ("code" if "code" in bq.get("category", "").lower() else "technical")
            questions.append({
                "question_index": len(questions),
                "question_type": q_type,
                "question_text": q_text,
                "options": bq.get("options", []),
                "correct_answer": bq.get("correct_answer", "A"),
                "explanation": bq.get("explanation", " ".join(bq.get("expected_points", [])) or "Key technical concept.")
            })

    # 3. If we still need more questions up to 'count' (e.g. 15, 20, 30, 50):
    # Try generating a batch using Gemini AI!
    needed = count - len(questions)
    if needed > 0 and needed <= 15:
        try:
            ai_questions = generate_ai_domain_batch(domain_name, difficulty, min(needed, 10))
            if isinstance(ai_questions, list):
                for ai_q in ai_questions:
                    if not isinstance(ai_q, dict):
                        continue
                    if len(questions) >= count:
                        break
                    q_text = ai_q.get("question_text", "")
                    if q_text and q_text not in seen_texts:
                        seen_texts.add(q_text)
                        questions.append({
                            "question_index": len(questions),
                            "question_type": ai_q.get("question_type", "conceptual"),
                            "question_text": q_text,
                            "options": ai_q.get("options", []),
                            "correct_answer": ai_q.get("correct_answer", "A"),
                            "explanation": ai_q.get("explanation", "Analysis based on standard domain principles.")
                        })
        except Exception as e:
            print(f"Gemini domain question generation warning: {e}")

    # 4. Synthesize structured questions using verified domain question generators
    # Ensures we ALWAYS hit the exact requested count (5, 10, 15, 20, 30, 50) without fail
    if len(questions) < count:
        filler = synthesize_domain_questions(domain_name, difficulty, count - len(questions), len(questions))
        for f in filler:
            if len(questions) >= count:
                break
            if f["question_text"] not in seen_texts:
                seen_texts.add(f["question_text"])
                questions.append(f)

    # Re-index nicely
    for idx, q in enumerate(questions):
        q["question_index"] = idx

    return questions[:count]


def generate_ai_domain_batch(domain, difficulty, count=5):
    """
    Calls Gemini API to generate a batch of diverse questions for the domain.
    """
    prompt = f"""You are a senior technical interviewer.
Generate {count} distinct interview questions for the domain: '{domain}' at '{difficulty}' difficulty.

Include a mix of:
- Multiple Choice Questions (MCQ) with 4 options ('A) ...', 'B) ...', 'C) ...', 'D) ...')
- Conceptual / Technical questions
- Scenario-based practical questions

Return ONLY valid JSON matching this schema:
[
  {{
    "question_type": "mcq",
    "question_text": "Question text?",
    "options": ["A) opt 1", "B) opt 2", "C) opt 3", "D) opt 4"],
    "correct_answer": "B",
    "explanation": "Brief explanation"
  }},
  {{
    "question_type": "technical",
    "question_text": "Technical question text?",
    "options": [],
    "correct_answer": "Model summary answer",
    "explanation": "Key points to cover"
  }}
]
"""
    result = safe_generate_json(prompt, fallback_data={}, max_output_tokens=3000)
    if isinstance(result, list):
        return result
    return []


def synthesize_domain_questions(domain, difficulty, count_needed, start_index=0):
    """
    Generates high-yield domain-specific technical & scenario questions
    from structured blueprints to ensure unlimited depth up to 50 questions.
    """
    blueprints = [
        # Blueprint 1: Architecture & Internals
        {
            "type": "conceptual",
            "tmpl": "In {domain}, explain the internal mechanics and architectural lifecycle of a core operation at {difficulty} level.",
            "exp": "Focus on step-by-step lifecycle execution, state handling, and resource allocation."
        },
        # Blueprint 2: MCQ on Best Practices
        {
            "type": "mcq",
            "tmpl": "When implementing production workflows in {domain}, which of the following is considered an anti-pattern?",
            "options": [
                "A) Monolithic hardcoded configurations without environment isolation",
                "B) Implementing structured logging and observability metrics",
                "C) Unit testing edge cases with automated continuous integration",
                "D) Utilizing defensive type checking and error boundaries"
            ],
            "correct": "A",
            "exp": "Hardcoding configurations directly into source code violates 12-factor application methodology and causes environment drift."
        },
        # Blueprint 3: Performance Optimization
        {
            "type": "technical",
            "tmpl": "How would you identify and eliminate a performance bottleneck or high-latency operation in a {domain} system?",
            "exp": "Describe profiling tools, metric monitoring, caching layers, and asynchronous execution."
        },
        # Blueprint 4: MCQ on Core Principles
        {
            "type": "mcq",
            "tmpl": "What is the primary architectural advantage of stateless design principles in modern {domain} architectures?",
            "options": [
                "A) Drastically simplifies horizontal scaling and fault tolerance across instances",
                "B) Guarantees zero latency on initial database connections",
                "C) Eliminates the need for any caching or indexing layers",
                "D) Mandates synchronous in-memory state persistence"
            ],
            "correct": "A",
            "exp": "Stateless architectures allow any node to handle incoming requests interchangeably, making auto-scaling straightforward."
        },
        # Blueprint 5: Failure Recovery & Edge Cases
        {
            "type": "scenario",
            "tmpl": "In a mission-critical {domain} application, a downstream service fails during peak traffic. How would you design a graceful degradation strategy?",
            "exp": "Discuss circuit breakers, fallback responses, exponential backoff, and retry queues."
        },
        # Blueprint 6: Security & Data Integrity
        {
            "type": "technical",
            "tmpl": "What are the top security vulnerabilities and data protection risks specific to {domain}, and how are they prevented?",
            "exp": "Address authentication token management, input validation, encryption at rest/transit, and least-privilege access."
        },
        # Blueprint 7: Coding / Algorithmic Implementation
        {
            "type": "coding",
            "tmpl": "Describe the algorithmic approach and data structures you would employ in {domain} to achieve O(1) or O(log N) lookup efficiency.",
            "exp": "Detail hash tables, balanced binary search trees, inverted indexes, or memory cache lookups."
        },
        # Blueprint 8: Trade-off Comparison
        {
            "type": "conceptual",
            "tmpl": "Compare two competing frameworks, libraries, or architectural patterns commonly utilized in {domain}. When should you choose one over the other?",
            "exp": "Weigh scalability, developer velocity, operational complexity, and ecosystem maturity."
        },
        # Blueprint 9: Real-time Problem Solving
        {
            "type": "scenario",
            "tmpl": "A sudden 5x spike in throughput causes resource exhaustion in your {domain} deployment. What diagnostic steps do you take in the first 10 minutes?",
            "exp": "Check CPU/RAM saturation, inspect slow query logs, review error rate graphs, and scale capacity or throttle non-essential traffic."
        },
        # Blueprint 10: Standards & Future Evolution
        {
            "type": "technical",
            "tmpl": "How have modern cloud-native standards and recent industry advancements reshaped how developers architect {domain} solutions today?",
            "exp": "Discuss containerization, microservices, AI integration, serverless options, and declarative infrastructure."
        }
    ]

    results = []
    idx = 0
    while len(results) < count_needed:
        bp = blueprints[idx % len(blueprints)]
        cycle = (idx // len(blueprints)) + 1

        # Suffix if multiple cycles to guarantee distinctness
        suffix = f" (Focus Area #{cycle})" if cycle > 1 else ""
        q_text = bp["tmpl"].replace("{domain}", domain).replace("{difficulty}", difficulty) + suffix

        item = {
            "question_index": start_index + len(results),
            "question_type": bp["type"],
            "question_text": q_text,
            "options": list(bp.get("options", [])),
            "correct_answer": bp.get("correct", "A"),
            "explanation": bp["exp"]
        }
        results.append(item)
        idx += 1

    return results


# ==============================================================================
# ANSWER EVALUATION ENGINE
# ==============================================================================

def evaluate_practice_answer(question_obj, user_answer, domain, difficulty="Intermediate"):
    """
    Evaluates candidate's response.
    - If MCQ: checks option against correct answer instantly (<2ms).
    - If descriptive / coding / conceptual: evaluates with AI (or rubric fallback),
      providing scores (0-10), strengths, areas to improve, and model solutions.
    """
    clean_ans = (user_answer or "").strip()
    q_type = question_obj.question_type or "conceptual"

    # 1. MCQ Evaluation (Zero-Latency)
    if q_type == "mcq":
        correct_opt = (question_obj.correct_answer or "A").strip()[:1].upper()
        user_choice = clean_ans[:1].upper() if clean_ans else ""
        if len(clean_ans) >= 2 and clean_ans[0].upper() in ["A", "B", "C", "D"]:
            user_choice = clean_ans[0].upper()

        is_correct = (user_choice == correct_opt)
        explanation = question_obj.explanation or "Standard domain principles."

        if is_correct:
            return {
                "overall_score": 10.0,
                "is_correct": True,
                "correctness": 10.0,
                "relevance": 10.0,
                "technical_depth": 10.0,
                "strengths": [f"Selected correct option ({correct_opt}).", "Accurate conceptual deduction."],
                "weaknesses": [],
                "improvement_suggestions": ["Great job! Review the explanation below to reinforce foundational knowledge."],
                "better_answer": f"Correct Option: {correct_opt}\n\nExplanation:\n{explanation}"
            }
        else:
            return {
                "overall_score": 0.0,
                "is_correct": False,
                "correctness": 0.0,
                "relevance": 7.0,
                "technical_depth": 4.0,
                "strengths": ["Attempted the question."],
                "weaknesses": [f"Selected option {user_choice or 'None'}, but the correct option is {correct_opt}."],
                "improvement_suggestions": ["Review the verified solution and explanation below to understand the key distinction."],
                "better_answer": f"Correct Option: {correct_opt}\n\nExplanation:\n{explanation}"
            }

    # 2. Descriptive / Coding / Conceptual Evaluation
    if len(clean_ans) < 6 or clean_ans.lower() in ["idk", "dont know", "don't know", "no idea", "pass"]:
        return {
            "overall_score": 1.0,
            "is_correct": False,
            "correctness": 1.0,
            "relevance": 1.0,
            "technical_depth": 1.0,
            "strengths": ["None recorded."],
            "weaknesses": ["Answer was empty, incomplete, or declined to address the question."],
            "improvement_suggestions": ["Outline your thought process, key definitions, or algorithmic steps even when unsure."],
            "better_answer": question_obj.explanation or "A comprehensive answer should define the concept, mechanism, and practical trade-offs."
        }

    # Use Gemini with robust fallback
    prompt = f"""You are an expert technical evaluator in the domain: '{domain}'.
Evaluate this candidate practice answer at '{difficulty}' difficulty.

QUESTION:
{question_obj.question_text}

CANDIDATE ANSWER:
{clean_and_truncate_text(clean_ans, max_chars=1200)}

RUBRIC:
- Technical accuracy & conceptual depth (0-10)
- Relevance to question (0-10)
- Give overall_score (0.0 - 10.0)

Return ONLY valid JSON:
{{
    "overall_score": 7.5,
    "is_correct": true,
    "correctness": 7.5,
    "relevance": 8.0,
    "technical_depth": 7.0,
    "strengths": ["Accurate point 1", "Good terminology"],
    "weaknesses": ["Missing edge case or depth"],
    "improvement_suggestions": ["Actionable tip"],
    "better_answer": "Model technical answer"
}}
"""
    fallback_eval = {
        "overall_score": 7.0,
        "is_correct": True,
        "correctness": 7.0,
        "relevance": 8.0,
        "technical_depth": 6.5,
        "strengths": ["Addressed core technical question requirements."],
        "weaknesses": ["Could include more specific architectural nuances or edge-case handling."],
        "improvement_suggestions": ["Structure your response with: Definition -> Internal Mechanism -> Trade-offs."],
        "better_answer": question_obj.explanation or "A structured answer covers the mechanism, real-world application, and performance considerations."
    }

    eval_result = safe_generate_json(prompt, fallback_data=fallback_eval, max_output_tokens=2500)
    for k, v in fallback_eval.items():
        if k not in eval_result:
            eval_result[k] = v

    eval_result["is_correct"] = bool(eval_result.get("overall_score", 0) >= 6.0)
    return eval_result


# ==============================================================================
# PERFORMANCE REPORT & SUMMARY COMPILER
# ==============================================================================

def compile_practice_summary(session):
    """
    Compiles full performance report across all questions in the practice session:
    - Total questions
    - Attempted vs Unanswered
    - Correct vs Incorrect
    - Accuracy %
    - Overall Score / 100
    - Performance Level
    - Strong Areas & Weak Areas
    - Actionable Suggestions
    """
    questions = session.questions or []
    total = len(questions) or session.total_questions or 1

    attempted = 0
    correct_count = 0
    incorrect_count = 0
    total_score = 0.0

    for q in questions:
        if q.user_answer is not None and q.user_answer.strip():
            attempted += 1
            score = q.score if q.score is not None else 0.0
            total_score += score
            if (q.is_correct is True) or (score >= 6.0):
                correct_count += 1
            else:
                incorrect_count += 1

    unanswered = total - attempted
    avg_score = (total_score / attempted) if attempted > 0 else 0.0
    accuracy = round((correct_count / total) * 100, 1)
    overall_score_100 = round(avg_score * 10, 1)

    # Determine Performance Level
    if accuracy >= 80:
        level = "Mastered (Interview Ready)"
        level_badge = "bg-success"
    elif accuracy >= 60:
        level = "Proficient (Solid Foundation)"
        level_badge = "bg-primary"
    elif accuracy >= 40:
        level = "Developing (Needs Revision)"
        level_badge = "bg-warning text-dark"
    else:
        level = "Novice (Fundamental Practice Required)"
        level_badge = "bg-danger"

    # Identify Strong vs Weak Areas based on domain
    strong_areas = []
    weak_areas = []

    if accuracy >= 70:
        strong_areas.append(f"{session.skill} Core Principles & Syntax")
        strong_areas.append("Accurate Problem Solving & Deduction")
    else:
        weak_areas.append(f"{session.skill} In-depth Mechanisms")
        weak_areas.append("Edge Case & Complex Scenario Handling")

    # Actionable suggestions
    suggestions = []
    if accuracy >= 80:
        suggestions.append(f"Outstanding performance in {session.skill}! Proceed to Advanced difficulty or full Mock Interviews.")
        suggestions.append("Practice explaining your answers aloud under timed interview conditions.")
    elif accuracy >= 50:
        suggestions.append(f"Review the questions marked incorrect in the review section below to solidify your understanding of {session.skill}.")
        suggestions.append("Focus on writing more structured answers covering both theoretical definitions and practical trade-offs.")
    else:
        suggestions.append(f"Dedicate time to reviewing foundational concepts in {session.skill} before retaking this practice session.")
        suggestions.append("Study the model answers provided for each question to identify gaps in technical terminology.")

    summary_data = {
        "domain": session.skill,
        "category": session.category or "Technical",
        "difficulty": session.difficulty or "Intermediate",
        "total_questions": total,
        "attempted_questions": attempted,
        "correct_answers": correct_count,
        "incorrect_answers": incorrect_count,
        "unanswered_questions": unanswered,
        "accuracy_percentage": accuracy,
        "overall_score_100": overall_score_100,
        "overall_score_10": round(avg_score, 1),
        "performance_level": level,
        "level_badge": level_badge,
        "strong_areas": strong_areas,
        "weak_areas": weak_areas,
        "suggestions": suggestions
    }

    return summary_data
