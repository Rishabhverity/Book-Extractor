export const sampleData = {
  project_name: 'AI Customer Support Training',
  business_outcomes: [
    {
      bo_id: 'BO-001',
      title: 'Reduce customer support handling time',
      description: 'Use AI-assisted workflows to reduce average handling time by 20%.'
    },
    {
      bo_id: 'BO-002',
      title: 'Improve first-contact resolution',
      description: 'Help agents resolve common customer issues during the first interaction.'
    },
    {
      bo_id: 'BO-003',
      title: 'Increase responsible AI awareness',
      description: 'Ensure support agents understand safe and responsible AI usage.'
    },
    {
      bo_id: 'BO-004',
      title: 'Standardise escalation decisions',
      description: 'Create a consistent escalation approach for complex cases.'
    }
  ],
  learning_objectives: [
    {
      lo_id: 'LO-001',
      title: 'Explain how AI agents support customer service workflows'
    },
    {
      lo_id: 'LO-002',
      title: 'Apply an AI-assisted response workflow to a customer query'
    },
    {
      lo_id: 'LO-003',
      title: 'Identify responsible AI risks in customer support'
    },
    {
      lo_id: 'LO-004',
      title: 'Choose the correct escalation path for a complex case'
    }
  ],
  trucs: [
    {
      truc_id: 'TRUC-001',
      title: 'AI Agent Fundamentals'
    },
    {
      truc_id: 'TRUC-002',
      title: 'Guided Customer Query Simulation'
    },
    {
      truc_id: 'TRUC-003',
      title: 'Responsible AI Risk Scenarios'
    }
  ],
  mappings: [
    { bo_id: 'BO-001', lo_id: 'LO-001', truc_id: 'TRUC-001' },
    { bo_id: 'BO-001', lo_id: 'LO-002', truc_id: 'TRUC-002' },
    { bo_id: 'BO-001', lo_id: 'LO-002', truc_id: 'TRUC-002' },
    { bo_id: 'BO-002', lo_id: 'LO-002' },
    { bo_id: 'BO-003', lo_id: 'LO-003', truc_id: 'TRUC-003' },
    { bo_id: 'BO-003', lo_id: 'LO-404', truc_id: 'TRUC-003' },
    { bo_id: 'BO-404', lo_id: 'LO-004', truc_id: 'TRUC-999' }
  ]
}
