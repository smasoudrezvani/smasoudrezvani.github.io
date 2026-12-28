// get the ninja-keys element
const ninja = document.querySelector('ninja-keys');

// add the home and posts menu items
ninja.data = [{
    id: "nav-home",
    title: "Home",
    section: "Navigation",
    handler: () => {
      window.location.href = "/";
    },
  },{id: "nav-research",
          title: "Research",
          description: "Papers and thesis.",
          section: "Navigation",
          handler: () => {
            window.location.href = "/publications/";
          },
        },{id: "nav-projects",
          title: "Projects",
          description: "The work behind the home page, one page each.",
          section: "Navigation",
          handler: () => {
            window.location.href = "/projects/";
          },
        },{id: "nav-blog",
          title: "Blog",
          description: "Posts on the books and courses I have read, grouped into series.",
          section: "Navigation",
          handler: () => {
            window.location.href = "/notes/";
          },
        },{id: "nav-paper-trail",
          title: "Paper Trail",
          description: "Academic papers I have read, am reading or plan to read, with notes in my own words.",
          section: "Navigation",
          handler: () => {
            window.location.href = "/reading-list/";
          },
        },{id: "nav-cv",
          title: "CV",
          description: "Experience and education",
          section: "Navigation",
          handler: () => {
            window.location.href = "/cv/";
          },
        },{id: "post-part-14-doing-the-right-thing",
        
          title: "Part 14: Doing the Right Thing",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-14-Doing-the-Right-Thing/";
          
        },
      },{id: "post-part-13-a-philosophy-of-streaming-systems",
        
          title: "Part 13: A Philosophy of Streaming Systems",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-13-A-Philosophy-of-Streaming-Systems/";
          
        },
      },{id: "post-part-12-stream-processing",
        
          title: "Part 12: Stream Processing",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-12-Stream-Processing/";
          
        },
      },{id: "post-part-11-batch-processing",
        
          title: "Part 11: Batch Processing",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-11-Batch-Processing/";
          
        },
      },{id: "post-part-10-consistency-and-consensus",
        
          title: "Part 10: Consistency and Consensus",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-10-Consistency-and-Consensus/";
          
        },
      },{id: "post-part-9-the-trouble-with-distributed-systems",
        
          title: "Part 9: The Trouble with Distributed Systems",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-9-The-Trouble-with-Distributed-Systems/";
          
        },
      },{id: "post-part-8-transactions",
        
          title: "Part 8: Transactions",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-8-Transactions/";
          
        },
      },{id: "post-part-7-sharding",
        
          title: "Part 7: Sharding",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-7-Sharding/";
          
        },
      },{id: "post-part-6-replication",
        
          title: "Part 6: Replication",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-6-Replication/";
          
        },
      },{id: "post-part-5-encoding-and-evolution",
        
          title: "Part 5: Encoding and Evolution",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-5-Encoding-and-Evolution/";
          
        },
      },{id: "post-part-4-storage-and-retrieval",
        
          title: "Part 4: Storage and Retrieval",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-4-Storage-and-Retrieval/";
          
        },
      },{id: "post-part-3-data-models-and-query-languages",
        
          title: "Part 3: Data Models and Query Languages",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-3-Data-Models-and-Query-Languages/";
          
        },
      },{id: "post-part-2-defining-non-functional-requirements",
        
          title: "Part 2: Defining Non-Functional Requirements",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-2-Defining-Nonfunctional-Requirements/";
          
        },
      },{id: "post-part-1-trade-offs-in-data-systems-architecture",
        
          title: "Part 1: Trade-Offs in Data Systems Architecture",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/DDIA-Part-1-Trade-Offs-in-Data-Systems-Architecture/";
          
        },
      },{id: "post-part-6-cooperation-and-division-bargaining-theory-and-coalitional-games",
        
          title: "Part 6: Cooperation and Division – Bargaining Theory and Coalitional Games",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Bargaining-and-Coalitions/";
          
        },
      },{id: "post-part-2-the-cornerstone-nash-equilibrium-in-normal-form-games",
        
          title: "Part 2: The Cornerstone – Nash Equilibrium in Normal Form Games",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Nash-Equilibrium/";
          
        },
      },{id: "post-part-3-embracing-randomness-mixed-strategy-nash-equilibrium",
        
          title: "Part 3: Embracing Randomness – Mixed Strategy Nash Equilibrium",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Mixed-Strategies/";
          
        },
      },{id: "post-part-4-games-through-time-extensive-form-and-backward-induction",
        
          title: "Part 4: Games Through Time – Extensive Form and Backward Induction",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Extensive-Games/";
          
        },
      },{id: "post-part-5-playing-in-the-dark-bayesian-games-and-incomplete-information",
        
          title: "Part 5: Playing in the Dark – Bayesian Games and Incomplete Information",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Bayesian-Games/";
          
        },
      },{id: "post-part-1-a-comprehensive-introduction-to-game-theory",
        
          title: "Part 1: A Comprehensive Introduction to Game Theory",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Game-theory-intro/";
          
        },
      },{id: "post-part-6-cutting-out-the-middleman-policy-gradient-methods",
        
          title: "Part 6: Cutting Out the Middleman – Policy Gradient Methods",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Policy-Gradient/";
          
        },
      },{id: "post-part-7-the-complete-alignment-pipeline-from-sft-to-advanced-rl",
        
          title: "Part 7: The Complete Alignment Pipeline — From SFT to Advanced RL",
        
        description: "A complete guide to how PPO, DPO, and GRPO transform language models from pattern copiers into reasoning agents.",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/PPO,-GRPO,-and-DPO/";
          
        },
      },{id: "post-part-5-breaking-the-table-function-approximation",
        
          title: "Part 5: Breaking the Table – Function Approximation",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Function-approximation/";
          
        },
      },{id: "post-part-4-a-cliffhanger-comparing-sarsa-q-learning-and-expected-sarsa",
        
          title: "Part 4: A Cliffhanger - Comparing SARSA, Q-Learning, and Expected SARSA",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Sarsa-vs.-qlearning/";
          
        },
      },{id: "post-10-rl-stability-tests-that-detect-collapse-before-rewards-drop",
        
          title: "10 RL Stability Tests That Detect Collapse Before Rewards Drop",
        
        description: "How to catch reinforcement learning collapse early with the right stability tests, before headline reward metrics tell you everything is fine.",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/RL-stability-tests/";
          
        },
      },{id: "post-part-3-stepping-into-the-world-tabular-value-based-methods",
        
          title: "Part 3: Stepping into the World – Tabular Value-Based Methods",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Tabular-methods/";
          
        },
      },{id: "post-part-2-the-multi-armed-bandit-mastering-the-art-of-choices",
        
          title: "Part 2: The Multi-Armed Bandit – Mastering the Art of Choices",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Armed-Bandit/";
          
        },
      },{id: "post-part-1-a-comprehensive-introduction-to-reinforcement-learning-rl",
        
          title: "Part 1: A Comprehensive Introduction to Reinforcement Learning (RL)",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/RL-intro/";
          
        },
      },{id: "post-beyond-correlation-a-guide-to-causal-inference-and-impact-evaluation",
        
          title: "Beyond Correlation: A Guide to Causal Inference and Impact Evaluation",
        
        description: "Navigating the Potential Outcomes Framework to extract true causal signals from observational data.",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/Causal-Inference-and-Impact-Evaluation/";
          
        },
      },{id: "post-optimizers-from-adam-to-muon",
        
          title: "Optimizers: From Adam to Muon",
        
        description: "",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/muon-optimizer/";
          
        },
      },{id: "news-wdae-gan-published-in-expert-systems-with-applications",
          title: 'WDAE-GAN published in Expert Systems with Applications.',
          description: "",
          section: "News",},{id: "news-trl-text2sql-grpo-is-public-with-its-evaluation-records-on-hugging-face",
          title: 'trl-text2sql-grpo is public, with its evaluation records on Hugging Face.',
          description: "",
          section: "News",},{id: "news-proposed-a-grpo-text-to-sql-example-to-hugging-face-trl-issue-9044",
          title: 'Proposed a GRPO text-to-SQL example to Hugging Face TRL (issue #9044).',
          description: "",
          section: "News",},{id: "projects-learning-to-rank-news-recommender",
          title: 'Learning-to-rank news recommender',
          description: "LambdaRank from scratch and position-bias correction, tested against a simulator with known relevance",
          section: "Projects",handler: () => {
              window.location.href = "/projects/mind-ltr/";
            },},{id: "projects-the-muon-optimizer",
          title: 'The Muon optimizer',
          description: "MSc thesis on when Muon beats AdamW and why, with a preprint in preparation",
          section: "Projects",handler: () => {
              window.location.href = "/projects/muon/";
            },},{id: "projects-rl-fine-tuning-for-text-to-sql",
          title: 'RL fine-tuning for text-to-SQL',
          description: "LoRA SFT, then GRPO on Ministral 3 3B, tested on databases never seen in training",
          section: "Projects",handler: () => {
              window.location.href = "/projects/text2sql-grpo/";
            },},{id: "projects-llm-support-ticket-triage",
          title: 'LLM support-ticket triage',
          description: "Llama-3.2-3B with 4-bit QLoRA that turns a support ticket into structured JSON",
          section: "Projects",handler: () => {
              window.location.href = "/projects/ticket-triage/";
            },},{
        id: 'social-cv',
        title: 'CV',
        section: 'Socials',
        handler: () => {
          window.open("/assets/pdf/Masoud_Rezvani_ML_Engineer_CV.pdf", "_blank");
        },
      },{
        id: 'social-linkedin',
        title: 'LinkedIn',
        section: 'Socials',
        handler: () => {
          window.open("https://www.linkedin.com/in/smasoudrezvani", "_blank");
        },
      },{
        id: 'social-scholar',
        title: 'Google Scholar',
        section: 'Socials',
        handler: () => {
          window.open("https://scholar.google.com/citations?user=V1flNroAAAAJ", "_blank");
        },
      },{
        id: 'social-github',
        title: 'GitHub',
        section: 'Socials',
        handler: () => {
          window.open("https://github.com/smasoudrezvani", "_blank");
        },
      },{
      id: 'light-theme',
      title: 'Change theme to light',
      description: 'Change the theme of the site to Light',
      section: 'Theme',
      handler: () => {
        setThemeSetting("light");
      },
    },
    {
      id: 'dark-theme',
      title: 'Change theme to dark',
      description: 'Change the theme of the site to Dark',
      section: 'Theme',
      handler: () => {
        setThemeSetting("dark");
      },
    },
    {
      id: 'system-theme',
      title: 'Use system default theme',
      description: 'Change the theme of the site to System Default',
      section: 'Theme',
      handler: () => {
        setThemeSetting("system");
      },
    },];
