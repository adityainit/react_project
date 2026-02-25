export type Role = "reporter" | "resolver" | "admin";

export type Status =
  | "OPEN"
  | "ASSIGNED"
  | "IN_PROGRESS"
  | "RESOLVED"
  | "CLOSED"
  | "ESCALATED";

export interface Incident {
  id: number;
  title: string;
  description: string;
  severity: string;
  status: Status;
  escalation_level: number;
  sla_deadline: string;
}