import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type CompareBy, type CompareOut, type Unit } from "../api";
import { useAuth } from "../auth";
import { count, label, percent, sortUnits, words } from "../format";
import { useFilter } from "../hooks";
import { EmptyState, ErrorNotice, SkeletonRows } from "../states";

const groupNames: Record<CompareBy, string> = {
  category: "Category",
  stage: "Stage of care",
  unit: "Unit",
};

const groupMeaning: Record<CompareBy, string> = {
  category: "Each row counts the labelled comments with that category from each group, across all issues and the filters above.",
  stage: "Each row counts the labelled comments about that stage of care from each group, across all issues and the filters above.",
  unit: "Each row counts the labelled comments recorded against that unit from each group, across all issues and the filters above.",
};

/** The comments page for one row, with the same unit and dates as the comparison. */
function commentsLink(by: CompareBy, key: string, filters: { unit?: string; from: string; to: string }, source?: string): string {
  const params = new URLSearchParams({ [by]: key, labelled: "true" });
  if (filters.unit && by !== "unit") params.set("unit", filters.unit);
  if (filters.from) params.set("date_from", filters.from);
  if (filters.to) params.set("date_to", filters.to);
  if (source) params.set("source", source);
  return `/comments?${params}`;
}

function CountCell({ value, max, to, label }: { value: number; max: number; to: string; label: string }) {
  return (
    <td className="num">
      <span className="share">
        <span className="share-track" aria-hidden="true">
          <span className="bar" style={{ width: percent(value / max) }} />
        </span>
        {value > 0 ? <Link to={to} aria-label={label}>{value}</Link> : value}
      </span>
    </td>
  );
}

export function ComparePage() {
  const { me } = useAuth();
  const isManager = me?.role === "manager";
  // Each filter reloads when applied, not on every arrow key. See hooks.ts.
  const by = useFilter<CompareBy>("category");
  const unit = useFilter("");
  const from = useFilter("");
  const to = useFilter("");
  const [units, setUnits] = useState<Unit[] | null>(null);
  const [unitError, setUnitError] = useState<unknown>(null);
  const scopedUnit = isManager ? me?.unit ?? undefined : unit.applied || undefined;
  const invalidRange = Boolean(from.value && to.value && from.value > to.value);
  const appliedInvalid = Boolean(from.applied && to.applied && from.applied > to.applied);

  useEffect(() => {
    if (isManager) return;
    let current = true;
    api.units().then(
      (result) => {
        if (current) setUnits(sortUnits(result));
      },
      (error: unknown) => {
        if (current) setUnitError(error);
      },
    );
    return () => {
      current = false;
    };
  }, [isManager]);

  return (
    <section>
      <div className="page-head">
        <h1>Compare patient or family and staff feedback</h1>
        {isManager && <p className="muted">Showing feedback from your unit, {me?.unit}.</p>}
      </div>

      <div className="toolbar compare-filters">
        <div className="field">
          <label htmlFor="compare-by">Group by</label>
          <select id="compare-by" {...by.props}>
            <option value="category">Category</option>
            <option value="stage">Stage of care</option>
            <option value="unit">Unit</option>
          </select>
        </div>
        {!isManager && (
          <div className="field">
            <label htmlFor="compare-unit">Unit</label>
            <select id="compare-unit" {...unit.props} disabled={!units}>
              <option value="">All units</option>
              {units?.map(({ code, name }) => <option key={code} value={code}>{code} ({name})</option>)}
            </select>
          </div>
        )}
        <div className="field">
          <label htmlFor="compare-from">From date</label>
          <input id="compare-from" type="date" {...from.props}
            aria-invalid={invalidRange} aria-describedby={invalidRange ? "compare-date-error" : undefined} />
        </div>
        <div className="field">
          <label htmlFor="compare-to">To date</label>
          <input id="compare-to" type="date" {...to.props}
            aria-invalid={invalidRange} aria-describedby={invalidRange ? "compare-date-error" : undefined} />
        </div>
      </div>
      {unitError !== null && (
        <div>
          <p>Unit choices could not load. Reload the page to try again.</p>
          <ErrorNotice error={unitError} />
        </div>
      )}
      {invalidRange || appliedInvalid ? (
        <div id="compare-date-error">
          <ErrorNotice error={new Error("Choose an end date on or after the start date.")} />
        </div>
      ) : (
        <CompareResults key={JSON.stringify([by.applied, scopedUnit, from.applied, to.applied])}
          by={by.applied} unit={scopedUnit} from={from.applied} to={to.applied} />
      )}
    </section>
  );
}

/** Says plainly whether the counts rest on labels a person has checked. */
function checkedLine(checked: number, total: number): string {
  if (checked === 0) {
    return `None of these ${count(total, "label")} has been checked by a person yet. All were set automatically, so treat the counts as a first look.`;
  }
  if (checked === total) return `All ${count(total, "label")} behind these counts have been checked by a person.`;
  return `${checked.toLocaleString()} of the ${count(total, "label")} behind these counts have been checked by a person. The other ${(total - checked).toLocaleString()} were set automatically and not yet checked.`;
}

function CompareResults({ by, unit, from, to }: { by: CompareBy; unit?: string; from: string; to: string }) {
  const [data, setData] = useState<CompareOut | null>(null);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    let current = true;
    api.compare({ by, unit, date_from: from || undefined, date_to: to || undefined }).then(
      (result) => {
        if (current) setData(result);
      },
      (cause: unknown) => {
        if (current) setError(cause);
      },
    );
    return () => {
      current = false;
    };
  }, [by, unit, from, to]);

  if (error !== null) return <ErrorNotice error={error} />;

  const filters = { unit, from, to };
  const max = Math.max(1, ...(data?.rows.map((row) => Math.max(row.patient, row.staff)) ?? []));
  return (
    <>
      <p role="status" className="muted">
        {data
          ? `Labelled comments: ${data.totals.patient.toLocaleString()} patient or family, ${data.totals.staff.toLocaleString()} staff.`
          : "Loading comparison."}
      </p>
      {data && data.totals.patient + data.totals.staff > 0 && (
        <p className="small">
          {checkedLine(data.checked, data.totals.patient + data.totals.staff)}
        </p>
      )}
      {data?.rows.length === 0 ? (
        <EmptyState>
          {data.totals.patient + data.totals.staff === 0 ? (
            <>
              <p>No labelled comments in this range.</p>
              <p className="muted">Change the filters or check whether feedback has been labelled.</p>
            </>
          ) : (
            <p>No category labels in this range. Group by stage or unit to see these comments.</p>
          )}
        </EmptyState>
      ) : (
        <>
          {data && <p className="small">Select a row name or a nonzero count to view its comments.</p>}
          <div className="table-wrap" tabIndex={0} aria-labelledby="compare-caption">
            <table className="data-table">
              <caption id="compare-caption">Feedback by {groupNames[by].toLowerCase()}</caption>
              <thead>
                <tr>
                  <th scope="col">{groupNames[by]}</th>
                  <th scope="col" className="num">Patient or family</th>
                  <th scope="col" className="num">Staff</th>
                  <th scope="col">Reported by</th>
                </tr>
              </thead>
              <tbody aria-busy={!data}>
                {!data && <SkeletonRows columns={["wide", "num", "num", "text"]} />}
                {data?.rows.map((row) => (
                  <tr key={row.key}>
                    <th scope="row"><Link to={commentsLink(by, row.key, filters)}>{label(row.key)}<span className="visually-hidden"> comments from both groups</span></Link></th>
                    <CountCell value={row.patient} max={max} to={commentsLink(by, row.key, filters, "patient_family")}
                      label={`View ${count(row.patient, "comment")} from patients or families, ${words(row.key)}`} />
                    <CountCell value={row.staff} max={max} to={commentsLink(by, row.key, filters, "staff")}
                      label={`View ${count(row.staff, "comment")} from staff, ${words(row.key)}`} />
                    <td>{row.only
                      ? <span className="badge badge-warn">{row.only === "patient" ? "Only patients or families" : "Only staff"}</span>
                      : "Both groups"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {data && <p className="muted small">{groupMeaning[data.by]}</p>}
          {data?.by === "category" && (
            <p className="muted small">Comments can count in more than one category. Comments without a category only appear in the totals.</p>
          )}
        </>
      )}
    </>
  );
}
