export type SummaryBlock = {
  type?: string;
  text?: string;
  citations?: number[];
};

export type Reference = {
  index: number;
  title: string;
  url: string;
};

export type AgenticResult = {
  request_id?: string;
  query?: string;
  summary?: string;
  summary_json?: {
    answer?: SummaryBlock[];
    references?: Reference[];
  };
};

export type ConversationItem = {
  request_id: string;
  query: string;
  summary: string;
  references: Reference[];
};

export type SseEvent = {
  event: string;
  data: string;
};
