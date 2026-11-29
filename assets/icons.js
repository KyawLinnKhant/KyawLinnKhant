/* Custom icons for skills and entries that have no official logo.
   Line icons share one style (24 grid, 1.8 stroke, round caps) and take the text colour. */
(() => {
  const line = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const dot = (x, y) => `<circle cx="${x}" cy="${y}" r="1.3" fill="currentColor" stroke="none"/>`;
  const I = {
    rl: line('<path d="M20 12a8 8 0 0 1-14.3 4.9"/><path d="M4 12a8 8 0 0 1 14.3-4.9"/><path d="M18.5 3v4.2h-4.2"/><path d="M5.5 21v-4.2h4.2"/><circle cx="12" cy="12" r="2"/>'),
    eye: line('<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>'),
    prompt: line('<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 10 3 2-3 2"/><path d="M12.5 15H17"/>'),
    fusion: line('<circle cx="12" cy="12" r="2"/><path d="M16.2 7.8a6 6 0 0 1 0 8.4"/><path d="M7.8 16.2a6 6 0 0 1 0-8.4"/><path d="M19.1 4.9a10 10 0 0 1 0 14.2"/><path d="M4.9 19.1a10 10 0 0 1 0-14.2"/>'),
    map: line('<path d="M9 4 3 6.5V20l6-2.5 6 2.5 6-2.5V4l-6 2.5z"/><path d="M9 4v13.5"/><path d="M15 6.5V20"/>'),
    dice: line('<rect x="3.5" y="3.5" width="17" height="17" rx="3"/>' + dot(8.5, 8.5) + dot(15.5, 8.5) + dot(12, 12) + dot(8.5, 15.5) + dot(15.5, 15.5)),
    layers: line('<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 12.5 9 5 9-5"/><path d="m3 16.5 9 5 9-5"/>'),
    rag: line('<path d="M13 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h5"/><path d="M13 3v5h6"/><path d="M13 3l6 5v3"/><circle cx="16" cy="16" r="3"/><path d="m21 21-2.8-2.8"/>'),
    agents: line('<circle cx="12" cy="5" r="2.2"/><circle cx="5" cy="18" r="2.2"/><circle cx="19" cy="18" r="2.2"/><path d="M10.9 7 6.1 16"/><path d="m13.1 7 4.8 9"/><path d="M7.2 18h9.6"/>'),
    copy: line('<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>'),
    infinity: line('<path d="M12 12c-2-2.7-3.6-4-5.5-4a4 4 0 0 0 0 8c1.9 0 3.5-1.3 5.5-4zm0 0c2 2.7 3.6 4 5.5 4a4 4 0 0 0 0-8c-1.9 0-3.5 1.3-5.5 4z"/>'),
    modes: line('<circle cx="7" cy="7" r="3.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1"/><path d="m7 13.5 4 7H3z"/><path d="M14 17h6M17 14v6"/>'),
    sim2real: line('<rect x="2.5" y="5" width="10" height="8" rx="1.5"/><path d="M5.5 16.5h4M7.5 13v3.5"/><path d="M14 9h3.5M16 7.5 17.5 9 16 10.5"/><path d="m18 12.5 3.5 2v4L18 20.5l-3.5-2v-4z"/>'),
    bell: line('<path d="M2.5 19.5h19"/><path d="M3 17.5c3.5 0 5-2.5 6.3-6.5S11 5.5 12 5.5s1.4 1.5 2.7 5.5 2.8 6.5 6.3 6.5"/>'),
    route: line('<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M8 19h7.5a3.5 3.5 0 0 0 0-7h-7a3.5 3.5 0 0 1 0-7H16"/>'),
    swarm: line('<circle cx="12" cy="4.5" r="1.8"/><circle cx="5" cy="11" r="1.8"/><circle cx="19" cy="11" r="1.8"/><circle cx="8" cy="19" r="1.8"/><circle cx="16" cy="19" r="1.8"/><circle cx="12" cy="12.5" r="1.8"/>'),
    drone: line('<circle cx="5.5" cy="5.5" r="2.5"/><circle cx="18.5" cy="5.5" r="2.5"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/><path d="m7.3 7.3 2.7 2.7m6.7-2.7L14 10m-6.7 6.7L10 14m6.7 2.7L14 14"/><rect x="10" y="10" width="4" height="4" rx="1"/>'),
    pipeline: line('<rect x="2.5" y="9" width="5" height="6" rx="1"/><rect x="9.5" y="9" width="5" height="6" rx="1"/><rect x="16.5" y="9" width="5" height="6" rx="1"/><path d="M7.5 12h2M14.5 12h2"/><path d="M19 9V6.5a1.5 1.5 0 0 0-1.5-1.5h-11A1.5 1.5 0 0 0 5 6.5V9"/>'),
    printer3d: line('<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 8h18"/><path d="m10 8 2 3 2-3"/><path d="M7 17.5h10M8.5 14.5h7"/>'),
    wrench: line('<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/>'),
    clipboard: line('<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1"/><path d="m9 11 2 2 4-4"/><path d="M9 17h6"/>'),
    systems: line('<rect x="9" y="3" width="6" height="5" rx="1"/><rect x="3" y="16" width="6" height="5" rx="1"/><rect x="15" y="16" width="6" height="5" rx="1"/><path d="M12 8v4M6 16v-4h12v4"/>'),
    cycle: line('<path d="M3 12a9 9 0 0 1 15.5-6.2L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-15.5 6.2L3 16"/><path d="M3 21v-5h5"/>'),
    box: line('<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9z"/><path d="m4 7.5 8 4.5 8-4.5"/><path d="M12 12v9"/><path d="m8 5.3 8 4.5"/>'),
    present: line('<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M12 16v4M8 20h8"/><path d="m7 12 3-3 2 2 4-4"/>'),
    team: line('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8"/><path d="M18 14a6.5 6.5 0 0 1 3.5 6"/>'),
    chart: line('<path d="M4 20h16"/><rect x="5.5" y="11" width="3" height="6" rx=".5"/><rect x="10.5" y="6" width="3" height="11" rx=".5"/><rect x="15.5" y="13" width="3" height="4" rx=".5"/>'),
    split: line('<circle cx="12" cy="4" r="2"/><circle cx="5" cy="20" r="2"/><circle cx="12" cy="20" r="2"/><circle cx="19" cy="20" r="2"/><path d="M12 6v12M12 10l-7 5.5V18M12 10l7 5.5V18"/>'),
    target: line('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/>' + dot(12, 12)),
    briefcase: line('<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/><path d="M3 13h18"/>'),
    car: line('<path d="M4 16.5V12l2.2-5h11.6L20 12v4.5z"/><path d="M4 12h16"/><circle cx="7.5" cy="16.5" r="1.8"/><circle cx="16.5" cy="16.5" r="1.8"/>'),
    heart: line('<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>'),
    /* Flags, drawn rather than emoji */
    mm: '<svg viewBox="0 0 24 16" aria-hidden="true"><rect width="24" height="5.34" fill="#FECB00"/><rect y="5.33" width="24" height="5.34" fill="#34B233"/><rect y="10.66" width="24" height="5.34" fill="#EA2839"/><path fill="#fff" d="M12 2.6l1.4 4.3h4.5l-3.6 2.7 1.4 4.3L12 11.2l-3.7 2.7 1.4-4.3-3.6-2.7h4.5z"/></svg>',
    gb: '<svg viewBox="0 0 60 30" aria-hidden="true"><clipPath id="gbc"><path d="M30 15h30v15zv15H0zH0V0zV0h30z"/></clipPath><path d="M0 0v30h60V0z" fill="#012169"/><path d="M0 0l60 30m0-30L0 30" stroke="#fff" stroke-width="6"/><path d="M0 0l60 30m0-30L0 30" clip-path="url(#gbc)" stroke="#C8102E" stroke-width="4"/><path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/><path d="M30 0v30M0 15h60" stroke="#C8102E" stroke-width="6"/></svg>',
    jp: '<svg viewBox="0 0 24 16" aria-hidden="true"><rect width="24" height="16" fill="#fff"/><circle cx="12" cy="8" r="4.8" fill="#BC002D"/></svg>',
  };
  const byName = {
    'Reinforcement Learning': 'rl', 'Computer Vision': 'eye', 'Prompt Engineering': 'prompt',
    'Sensor Fusion / SLAM': 'fusion', 'Sensor Fusion': 'fusion', 'SLAM': 'map', 'Domain Randomisation': 'dice',
    'Foundation Models (VLA/SLM)': 'layers', 'RAG Systems': 'rag', 'Multi-Agent RL (MARL)': 'agents',
    'Imitation Learning': 'copy', 'Continual Learning': 'infinity', 'Multi-Modal AI': 'modes',
    'Sim2Real Transfer': 'sim2real', 'EKF / State Estimation': 'bell', 'Motion Planning': 'route',
    'Swarm Autonomy': 'swarm', 'UAV / Drone Control': 'drone', 'MLOps': 'pipeline',
    '3D Printing (FDM)': 'printer3d', 'Rapid Prototyping': 'wrench', 'Project Management': 'clipboard',
    'Systems Thinking': 'systems', 'Rapid Iteration': 'cycle', 'Client Delivery': 'box',
    'Technical Communication': 'present', 'Cross-Functional Collaboration': 'team', 'Stakeholder Reporting': 'chart',
    'Problem Decomposition': 'split', 'Precision and Reliability': 'target',
    'Burmese (native)': 'mm', 'English (professional)': 'gb', 'Japanese (beginner)': 'jp',
    'Freelance, self-employed': 'briefcase', 'U Thein Han Car Workshop, Yangon, Myanmar': 'car',
    'Mental Health and Peer Support Programme': 'heart',
  };
  window.ICONS = { get: (name) => I[byName[name]] || null, flag: (name) => ['mm', 'gb', 'jp'].includes(byName[name]) };
})();
