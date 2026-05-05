export const VALIDATION_DOC = JSON.stringify({
  name: 'Agent Alpha',
  status: 'pending',
  email: 'not-valid',
  score: 150,
}, null, 2)

export const VALIDATION_SCHEMA = JSON.stringify({
  type: 'object',
  required: ['name', 'email', 'role'],
  properties: {
    name:   { type: 'string' },
    email:  { type: 'string', pattern: '^[\\w.]+@[\\w.]+$' },
    role:   { type: 'string', enum: ['admin', 'user', 'viewer'] },
    status: { type: 'string', enum: ['active', 'inactive'] },
    score:  { type: 'integer', minimum: 0, maximum: 100 },
  },
  additionalProperties: false,
}, null, 2)

export const SCHEMA_V1 = JSON.stringify({
  type: 'object',
  required: ['id', 'name'],
  properties: {
    id:   { type: 'integer' },
    name: { type: 'string' },
    age:  { type: 'integer' },
  },
}, null, 2)

export const SCHEMA_V2 = JSON.stringify({
  type: 'object',
  required: ['id', 'name'],
  properties: {
    id:    { type: 'string' },
    name:  { type: 'string' },
    email: { type: 'string' },
  },
}, null, 2)

export const COVERAGE_DOC = JSON.stringify({
  name: 'Bob',
  age: 40,
  unknown_field: 'surprise',
}, null, 2)

export const COVERAGE_SCHEMA = JSON.stringify({
  type: 'object',
  properties: {
    name:  { type: 'string' },
    email: { type: 'string' },
    age:   { type: 'integer' },
    address: {
      type: 'object',
      properties: {
        street: { type: 'string' },
        city:   { type: 'string' },
      },
    },
  },
}, null, 2)

export const A2A_CARD_V1 = JSON.stringify({
  name: 'Agent Alpha',
  version: '1.0',
  skills: [
    { id: 's1', name: 'text_analysis', version: '1.0' },
    { id: 's2', name: 'translation',   version: '1.0' },
  ],
  capabilities: ['read', 'write'],
}, null, 2)

export const A2A_CARD_V2 = JSON.stringify({
  name: 'Agent Alpha',
  version: '2.0',
  skills: [
    { id: 's1', name: 'text_analysis',  version: '2.0' },
    { id: 's3', name: 'summarization',  version: '1.0' },
  ],
  capabilities: ['read', 'write', 'execute'],
}, null, 2)
