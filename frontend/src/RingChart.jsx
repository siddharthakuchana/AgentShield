import { useState } from "react";

/** Concentric progress rings against a shared total. Center shows the aggregate
 *  count and switches to the hovered or focused ring. */
export function RingChart({
  data,
  size = 188,
  centerLabel = "Total events",
  centerValue,
}) {
  const [active, setActive] = useState(null);
  const stroke = 11;
  const gap = 7;
  const c = size / 2;
  const current = active !== null ? data[active] : null;

  return (
    <div className="ring-chart" style={{ width: size, height: size }}>
      <svg
        viewBox={`0 0 ${size} ${size}`}
        role="img"
        aria-label="Event breakdown ring chart"
      >
        {data.map((item, i) => {
          const r = c - stroke / 2 - 2 - i * (stroke + gap);
          const circ = 2 * Math.PI * r;
          const pct = item.maxValue
            ? Math.min(item.value / item.maxValue, 1)
            : 0;

          return (
            <g
              key={item.label}
              className="ring"
              tabIndex={0}
              onMouseEnter={() => setActive(i)}
              onMouseLeave={() => setActive(null)}
              onFocus={() => setActive(i)}
              onBlur={() => setActive(null)}
              opacity={active === null || active === i ? 1 : 0.3}
            >
              <circle
                cx={c}
                cy={c}
                r={r}
                fill="none"
                stroke="#222228"
                strokeWidth={stroke}
              />
              {pct > 0 && (
                <circle
                  cx={c}
                  cy={c}
                  r={r}
                  fill="none"
                  stroke={item.color}
                  strokeWidth={stroke}
                  strokeLinecap="round"
                  strokeDasharray={`${circ * pct} ${circ}`}
                  transform={`rotate(-90 ${c} ${c})`}
                />
              )}
            </g>
          );
        })}
      </svg>

      <div className="ring-center">
        <strong>{current ? current.value : centerValue}</strong>
        <span>{current ? current.label : centerLabel}</span>
      </div>
    </div>
  );
}
