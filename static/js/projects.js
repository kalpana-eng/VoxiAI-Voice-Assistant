const filters = [
  'All Projects',
  'Websites',
  'Dashboards',
  'AI Tools',
  'Automation',
  'Web Apps',
  'Internal Projects',
  'Demo Projects',
  'Live Demos',
];

const projects = [
  {
    title: 'AI Hiring Assistant',
    slug: 'ai-hiring-assistant',
    category: 'AI Tools',
    status: 'Demo Project',
    shortDescription: 'An AI-assisted HR screening workflow for collecting candidate details, resume inputs, screening questions, and recruiter-ready summaries.',
    problem: 'Recruiters spend too much time reading every response manually.',
    solution: 'A chatbot-style screening flow that captures structured candidate data and helps shortlist faster.',
    technologies: ['React', 'Node.js', 'Google Sheets', 'AI Chatbot'],
    assets: { liveDemo: '', github: '', screenshots: true, caseStudy: true },
    features: ['Candidate intake flow', 'Screening questions', 'Structured recruiter summaries', 'Shortlist-ready data capture'],
    workflow: 'Candidate details are collected through a guided flow, organized into structured records, and summarized for faster recruiter review.',
  },
  {
    title: 'Lead Control Dashboard',
    slug: 'lead-control-dashboard',
    category: 'Dashboards',
    status: 'Internal Project',
    shortDescription: 'A dashboard concept for tracking leads, follow-ups, project inquiries, and client communication status.',
    problem: 'Small teams lose leads because follow-ups are scattered across WhatsApp, forms, and manual notes.',
    solution: 'A central dashboard to track lead source, status, priority, next action, and conversion stage.',
    technologies: ['React', 'Node.js', 'Dashboard UI', 'Data Tables'],
    assets: { liveDemo: '', github: '', screenshots: true, caseStudy: true },
    features: ['Lead status tracking', 'Priority labels', 'Next-action reminders', 'Conversion stage overview'],
    workflow: 'New inquiries enter one lead list where the team can track source, follow-up status, next action, and progress.',
  },
  {
    title: 'AI Website Concierge',
    slug: 'ai-website-concierge',
    category: 'AI Tools',
    status: 'Demo Project',
    shortDescription: 'An AI assistant concept for websites that can answer visitor questions, qualify leads, and guide users to the right service.',
    problem: 'Website visitors often leave without contacting because they do not know what to ask or where to go.',
    solution: 'A guided AI assistant that explains services, collects requirements, and sends qualified leads to the team.',
    technologies: ['React', 'AI Chatbot', 'Node.js'],
    assets: { liveDemo: '', github: '', screenshots: true, caseStudy: true },
    features: ['Visitor question handling', 'Service guidance', 'Requirement capture', 'Lead qualification'],
    workflow: 'Visitors ask questions, receive guided service answers, and can submit clear project requirements before leaving the website.',
  },
  {
    title: 'Business Website System',
    slug: 'business-website-system',
    category: 'Websites',
    status: 'Demo Project',
    shortDescription: 'A premium business website structure with service pages, project request flow, trust policies, and lead capture.',
    problem: 'Many small businesses need a professional website but do not have clear service structure or conversion flow.',
    solution: 'A clean website system with clear services, CTA sections, trust content, and project inquiry workflow.',
    technologies: ['React', 'Responsive UI', 'Form Handling'],
    assets: { liveDemo: '#', github: '', screenshots: true, caseStudy: true },
    features: ['Service page structure', 'Trust content areas', 'Project request flow', 'Lead capture sections'],
    workflow: 'Visitors understand the service, review trust content, and submit a project inquiry through a clear conversion path.',
  },
  {
    title: 'Project Request Workflow',
    slug: 'project-request-workflow',
    category: 'Automation',
    status: 'Internal Project',
    shortDescription: 'A structured project inquiry system that collects requirements, budget, timeline, and client contact details.',
    problem: 'Unclear project requests create confusion, wrong quotes, and delivery delays.',
    solution: 'A clear form-based workflow that captures project scope before quotation and payment.',
    technologies: ['React', 'Forms', 'Email Notification', 'Backend API'],
    assets: { liveDemo: '', github: '', screenshots: true, caseStudy: true },
    features: ['Requirement collection', 'Budget and timeline fields', 'Email notification', 'Backend-ready submission flow'],
    workflow: 'Clients share scope details before quotation, helping both sides understand the project before payment starts.',
  },
  {
    title: 'Admin Visibility Dashboard',
    slug: 'admin-visibility-dashboard',
    category: 'Dashboards',
    status: 'Internal Project',
    shortDescription: 'A dashboard concept for small teams to track active projects, pending tasks, payment status, and client approvals.',
    problem: 'Freelance teams often manage everything manually and miss important project updates.',
    solution: 'A simple admin dashboard that shows project status, milestones, approvals, and payment stages.',
    technologies: ['React', 'Node.js', 'Dashboard UI', 'Data Management'],
    assets: { liveDemo: '', github: '', screenshots: true, caseStudy: true },
    features: ['Project status overview', 'Milestone tracking', 'Approval checkpoints', 'Payment stage visibility'],
    workflow: 'The team can quickly review current project health, pending approvals, and payment milestones in one dashboard.',
  },
];

const techStack = [
  'React',
  'Node.js',
  'Express',
  'PostgreSQL',
  'Google Sheets',
  'AppScript',
  'APIs',
  'AI Chatbots',
  'Dashboard UI',
  'Automation Workflows',
  'Responsive UI',
  'Payment Link Workflow',
];

const filterRoot = document.getElementById('projectFilters');
const projectGrid = document.getElementById('projectGrid');
const caseStudyRoot = document.getElementById('caseStudy');
const techRoot = document.getElementById('techStack');

let activeFilter = 'All Projects';
let activeProjectSlug = projects[0].slug;

function statusTone(status) {
  if (status.includes('Internal')) return 'internal';
  if (status.includes('Client')) return 'client';
  if (status.includes('Coming')) return 'soon';
  return 'demo';
}

function matchesFilter(project) {
  if (activeFilter === 'All Projects') return true;
  if (activeFilter === 'Live Demos') return Boolean(project.assets.liveDemo);
  if (activeFilter === 'Demo Projects') return project.status.includes('Demo');
  if (activeFilter === 'Internal Projects') return project.status.includes('Internal');
  if (activeFilter === 'Web Apps') return project.category === 'Web Apps';
  return project.category === activeFilter;
}

function renderFilters() {
  filterRoot.innerHTML = filters.map((filter) => `
    <button class="filter-tab ${filter === activeFilter ? 'active' : ''}" type="button" data-filter="${filter}">
      ${filter}
    </button>
  `).join('');
}

function assetLabel(project) {
  const labels = [
    project.assets.liveDemo ? 'Live Demo' : 'Live Demo coming soon',
    project.assets.screenshots ? 'Screenshot' : 'Screenshot coming soon',
    project.assets.github ? 'GitHub' : 'GitHub coming soon',
    project.assets.caseStudy ? 'Case Study' : 'Case Study coming soon',
  ];
  return labels.map((label) => `<span>${label}</span>`).join('');
}

function renderProjects() {
  const visibleProjects = projects.filter(matchesFilter);
  projectGrid.innerHTML = visibleProjects.map((project) => `
    <article class="project-card ${project.slug === activeProjectSlug ? 'selected' : ''}">
      <div class="project-card-top">
        <span class="project-type">${project.category}</span>
        <span class="status-badge ${statusTone(project.status)}">${project.status}</span>
      </div>
      <h3>${project.title}</h3>
      <p>${project.shortDescription}</p>
      <div class="problem-box">
        <strong>Problem solved</strong>
        <span>${project.problem}</span>
      </div>
      <div class="mini-tech">${project.technologies.map((tech) => `<span>${tech}</span>`).join('')}</div>
      <div class="asset-row">${assetLabel(project)}</div>
      ${project.assets.liveDemo ? '' : '<p class="private-note">Private / internal preview. Public details will be added after approval.</p>'}
      <div class="card-actions">
        <button class="primary-button" type="button" data-case-study="${project.slug}">View Case Study</button>
        ${project.assets.liveDemo ? `<a class="ghost-button" href="${project.assets.liveDemo}">Live Demo</a>` : '<button class="ghost-button disabled" type="button" disabled>Coming soon</button>'}
      </div>
    </article>
  `).join('') || '<p class="empty-state">No projects match this filter yet. More public previews will be added as they are ready.</p>';
}

function renderCaseStudy() {
  const project = projects.find((item) => item.slug === activeProjectSlug) || projects[0];
  caseStudyRoot.innerHTML = `
    <div class="section-heading">
      <h2>${project.title} Case Study</h2>
      <p>A client-friendly look at the problem, solution, workflow, and current status.</p>
    </div>
    <div class="case-study panel">
      <div class="case-main">
        <span class="project-type">${project.category}</span>
        <h3>Project Overview</h3>
        <p>${project.shortDescription}</p>
        <h4>Business Problem</h4>
        <p>${project.problem}</p>
        <h4>Our Solution</h4>
        <p>${project.solution}</p>
        <h4>Workflow</h4>
        <p>${project.workflow}</p>
        <h4>Screenshots / Preview</h4>
        <div class="preview-placeholder">Screenshot placeholder</div>
      </div>
      <aside class="case-side">
        <div>
          <h4>Key Features</h4>
          <ul>${project.features.map((feature) => `<li>${feature}</li>`).join('')}</ul>
        </div>
        <div>
          <h4>Technology Used</h4>
          <div class="mini-tech">${project.technologies.map((tech) => `<span>${tech}</span>`).join('')}</div>
        </div>
        <div>
          <h4>Current Status</h4>
          <span class="status-badge ${statusTone(project.status)}">${project.status}</span>
          <p>Public links and deeper case study details will be added when available or approved.</p>
        </div>
        <div class="similar-cta">
          <h4>Want something similar?</h4>
          <p>Have a similar idea? Share your requirement and we'll help you plan the right solution.</p>
          <a class="primary-button" href="#start-project">Start a Project</a>
        </div>
      </aside>
    </div>
  `;
}

function renderTechStack() {
  techRoot.innerHTML = techStack.map((tech) => `<span class="tech-badge">${tech}</span>`).join('');
}

filterRoot.addEventListener('click', (event) => {
  const button = event.target.closest('[data-filter]');
  if (!button) return;
  activeFilter = button.dataset.filter;
  const visibleProject = projects.find(matchesFilter);
  if (visibleProject && !matchesFilter(projects.find((project) => project.slug === activeProjectSlug))) {
    activeProjectSlug = visibleProject.slug;
    renderCaseStudy();
  }
  renderFilters();
  renderProjects();
});

projectGrid.addEventListener('click', (event) => {
  const button = event.target.closest('[data-case-study]');
  if (!button) return;
  activeProjectSlug = button.dataset.caseStudy;
  renderProjects();
  renderCaseStudy();
  caseStudyRoot.scrollIntoView({ behavior: 'smooth', block: 'start' });
});

renderFilters();
renderProjects();
renderCaseStudy();
renderTechStack();
