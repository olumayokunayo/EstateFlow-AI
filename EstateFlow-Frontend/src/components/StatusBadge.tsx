type Props = { value: string | null | undefined };

const labels: Record<string, string> = {
  NEW: "New",
  UNDER_REVIEW: "Under review",
  AWAITING_INFORMATION: "Awaiting information",
  CONTACTED: "Contacted",
  VIEWING_ARRANGED: "Viewing arranged",
  CLOSED: "Closed",
  PENDING: "Pending",
  PROCESSING: "Processing",
  AWAITING_REVIEW: "Awaiting review",
  FAILED: "Failed",
  APPROVED: "Approved",
  REJECTED: "Rejected",
  NOT_CHECKED: "Not checked",
  NEW_CUSTOMER: "New customer",
  MATCHED: "Matched",
  REVIEW_REQUIRED: "Review required",
  MATCH: "Match",
  CONFLICT: "Conflict",
  UNCERTAIN: "Uncertain",
  COMPLETED: "Completed",
  rental: "Rental",
  sales: "Sales",
  unknown: "Unknown",
};

export default function StatusBadge({ value }: Props) {
  const key = value ?? "UNKNOWN";
  const tone =
    ["APPROVED", "MATCHED", "COMPLETED", "CONTACTED"].includes(key) ? "green" :
    ["FAILED", "CONFLICT", "REVIEW_REQUIRED", "REJECTED"].includes(key) ? "red" :
    ["PENDING", "AWAITING_REVIEW", "UNDER_REVIEW", "UNCERTAIN", "AWAITING_INFORMATION"].includes(key) ? "amber" :
    ["CLOSED", "NOT_CHECKED"].includes(key) ? "slate" : "blue";
  return <span className={`badge badge-${tone}`}><i />{labels[key] ?? key.replaceAll("_", " ")}</span>;
}
