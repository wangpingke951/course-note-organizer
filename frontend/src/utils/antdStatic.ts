import type { MessageInstance } from 'antd/es/message/interface'

let messageApi: MessageInstance | null = null

export function setMessageApi(api: MessageInstance) {
  messageApi = api
}

export function messageSuccess(content: string) {
  messageApi?.success(content)
}

export function messageError(content: string) {
  messageApi?.error(content)
}

export function messageWarning(content: string) {
  messageApi?.warning(content)
}

export function messageInfo(content: string) {
  messageApi?.info(content)
}
