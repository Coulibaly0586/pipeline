import type { CourseIcon as IconName } from "@/lib/types";
import { BadgeActions } from "./BadgeActions";

const TONES: Record<IconName, [string, string]> = {
  container: ["#0f7b6c", "#3fc1a8"],
  terminal: ["#a15c07", "#f0b257"],
  cluster: ["#3d4fb8", "#93a3f5"],
  infra: ["#7a3fa8", "#c79bef"],
  shield: ["#b4232c", "#f2878c"],
  flow: ["#0b6e99", "#7cc7ea"],
  branch: ["#4d7a12", "#a8c070"],
  gear: ["#a3306f", "#d98cb4"],
  chart: ["#9a5b00", "#e0b45c"],
  sync: ["#0d7377", "#6cc4c8"],
  lock: ["#8a2a3c", "#e08a9a"],
  key: ["#7a6300", "#e8cf6a"],
  network: ["#155e8c", "#6fb0e8"],
  fox: ["#a3410f", "#f0915a"],
  pager: ["#a3332a", "#ec8a7f"],
};

type Props = {
  id: string;
  courseTitle: string;
  moduleTitle: string;
  icon: IconName;
  earned: boolean;
  owner: string;
  progress: string; // ex. « 4/6 chapitres »
  shareUrl: string;
};

/** Badge de compétence : un SVG autonome, téléchargeable tel quel. */
export function SkillBadge({ id, courseTitle, moduleTitle, icon, earned, owner, progress, shareUrl }: Props) {
  const [dark, light] = TONES[icon];
  const svgId = `badge-${id}`;
  const lines = moduleTitle.length > 22 ? splitTitle(moduleTitle) : [moduleTitle];

  return (
    <figure className={`skill-badge ${earned ? "is-earned" : "is-locked"}`}>
      <svg id={svgId} viewBox="0 0 240 280" width="160" height="187" role="img" aria-label={`Badge ${moduleTitle}`}
        xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id={`${svgId}-g`} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor={earned ? light : "#9aa0a6"} />
            <stop offset="1" stopColor={earned ? dark : "#5f6368"} />
          </linearGradient>
        </defs>
        {/* Hexagone */}
        <path d="M120 8 222 66v116L120 240 18 182V66Z" fill={`url(#${svgId}-g)`} />
        <path d="M120 24 208 74v100L120 224 32 174V74Z" fill="none" stroke="#ffffff" strokeOpacity="0.35" strokeWidth="2" />
        <text x="120" y="70" textAnchor="middle" fill="#ffffff" fontFamily="ui-monospace, monospace" fontSize="13" fontWeight="700" letterSpacing="1">
          ▸ PIPELINE
        </text>
        {lines.map((line, i) => (
          <text key={line} x="120" y={118 + i * 24} textAnchor="middle" fill="#ffffff" fontFamily="system-ui, sans-serif" fontSize="20" fontWeight="700">
            {line}
          </text>
        ))}
        <text x="120" y={lines.length > 1 ? 178 : 158} textAnchor="middle" fill="#ffffff" fillOpacity="0.85" fontFamily="system-ui, sans-serif" fontSize="12">
          {courseTitle.split(" - ")[0]}
        </text>
        {/* Ruban */}
        <path d="M60 238h120l-10 18 10 18H60l10-18Z" fill={earned ? dark : "#5f6368"} />
        <text x="120" y="261" textAnchor="middle" fill="#ffffff" fontFamily="system-ui, sans-serif" fontSize="11" fontWeight="700">
          {earned ? `VALIDÉ · ${owner.slice(0, 14)}` : "À DÉBLOQUER"}
        </text>
      </svg>
      <figcaption>
        <strong>{moduleTitle}</strong>
        <span className="muted">{earned ? "Compétence validée" : progress}</span>
        {earned && <BadgeActions svgId={svgId} fileName={`pipeline-${id}.svg`} shareUrl={shareUrl} />}
      </figcaption>
    </figure>
  );
}

function splitTitle(title: string): string[] {
  const words = title.split(" ");
  const half = Math.ceil(words.length / 2);
  return [words.slice(0, half).join(" "), words.slice(half).join(" ")];
}
