
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface AskRequest {
  question: string
  top_k?: number
}

export interface PolicySource {
  document: string
  issuer: string
  page: number
}

export interface AskResponse {
  question: string
  answer: string
  sources: PolicySource[]
  citation_validation: {
    is_valid: boolean
    total_citations: number
    valid_citations: number
    invalid_citations: string[]
  }
  answer_reliability: {
    is_reliable: boolean
    status: string
  }
}

export const askPolicyQuestion = async (
  question: string
): Promise<AskResponse> => {
  const response = await api.post<AskResponse>('/ask', {
    question,
    top_k: 5,
  })

  return response.data
}

export default api
