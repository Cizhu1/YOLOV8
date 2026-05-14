import request from './request'

export function askAssistant(question, context = '') {
  return request.post('/assistant/chat', {
    question,
    context
  })
}
