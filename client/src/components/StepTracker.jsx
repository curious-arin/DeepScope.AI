
const steps = ["Search", "Read", "Write", "Review"];

export default function StepTracker({ statuses }) {
  return (
    <ol className="step-grid">
      {steps.map((name, i) => (
        <li
          key={name}
          className={`step-card status-${statuses[i] || "waiting"}`}
        >
          <div className="step-header">
            <span>0{i + 1}</span>
            <span className="step-dot" />
          </div>

          <strong>{name}</strong>

          <span className="step-label">
            {statuses[i] === "running" ? "In progress" :
             statuses[i] === "done" ? "Complete" :
             statuses[i] === "error" ? "Failed" : "Waiting"}
          </span>
        </li>
      ))}
    </ol>
  );
}
