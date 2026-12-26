import { html, nothing, type TemplateResult } from "lit";
import {
  type AutoOverviewState,
  type HaEntityRegistryEntry,
  type HaRepoMeta,
  type OverviewHassApi,
  fmtNumber,
  fmtPercent,
  fmtRelative,
  renderAreaTimeChartSvg,
  renderAsyncView,
  renderBarComparison,
  renderBentoKpiCard,
  renderDonutChartSvg,
  renderHeroCard,
  renderStatusPill,
} from "@faserf/ha-ui";

export interface AegisbotCustomActions {
  onRefresh: () => void;
  onCallService: (domain: string, service: string, data?: Record<string, unknown>) => void;
  chatId: string;
  draftMessage: string;
  onChatIdChange: (val: string) => void;
  onDraftChange: (val: string) => void;
  actionStatus?: string;
  actionError?: boolean;
}

interface AegisbotSummary {
  entities: HaEntityRegistryEntry[];
  total: number;
  online: number;
  unavailable: number;
  healthPct: number;
  controlsCount: number;
  sensors: HaEntityRegistryEntry[];
  platformCounts: Array<{ label: string; value: number; displayValue: string }>;
  lastUpdated: string | null;
}

function summarize(hass: OverviewHassApi | undefined, state: AutoOverviewState): AegisbotSummary | null {
  if (!state.entities.length) return null;
  const states = hass?.states ?? {};
  let online = 0;
  let unavailable = 0;
  let lastUpdated: string | null = null;
  const counts = new Map<string, number>();

  for (const ent of state.entities) {
    const domain = ent.entity_id.split(".")[0] || "other";
    counts.set(domain, (counts.get(domain) ?? 0) + 1);
    const st = states[ent.entity_id];
    const val = st?.state ?? "unknown";
    if (val === "unavailable" || val === "unknown") {
      unavailable += 1;
    } else {
      online += 1;
    }
    if (st?.last_updated && (!lastUpdated || st.last_updated > lastUpdated)) {
      lastUpdated = st.last_updated;
    }
  }

  const total = state.entities.length;
  const controlsCount = state.entities.filter(
    (e) => e.entity_id.startsWith("switch.") || e.entity_id.startsWith("button.") || e.entity_id.startsWith("select."),
  ).length;

  return {
    entities: state.entities,
    total,
    online,
    unavailable,
    healthPct: total > 0 ? online / total : 0,
    controlsCount,
    sensors: state.entities.filter((e) => e.entity_id.startsWith("sensor.") || e.entity_id.startsWith("binary_sensor.")),
    platformCounts: [...counts.entries()]
      .sort((a, b) => b[1] - a[1])
      .map(([label, value]) => ({ label, value, displayValue: fmtNumber(value) })),
    lastUpdated,
  };
}

export function renderCustomView(
  meta: HaRepoMeta,
  hass: OverviewHassApi | undefined,
  state: AutoOverviewState,
  actions?: AegisbotCustomActions,
): TemplateResult {
  const data = summarize(hass, state);
  const asyncInput = {
    loading: Boolean(state.loading) && !data,
    error: state.error || null,
    data,
    isEmpty: (d: AegisbotSummary | null) => !d || d.total === 0,
  };

  return html`
    <div class="ha-tab-enter ab-stack">
      ${renderHeroCard({
        eyebrow: `${meta.domain} · telegram gateway`,
        value: meta.panelConfig?.customSubpage?.label || "AegisBot Command",
        subtitle: "Bot health, secure Telegram relay actions & diagnostics",
        badge: renderStatusPill(`v${meta.version}`, "accent"),
      })}

      ${renderAsyncView(asyncInput, {
        skeletonCount: 4,
        emptyHeading: "No AegisBot entities discovered",
        emptyDescription: "Connect or reload AegisBot to inspect bot telemetry, security controls, and Telegram proxy services.",
        emptyActionLabel: actions ? "Reload Entities" : undefined,
        onEmptyAction: actions?.onRefresh,
        errorHeading: "Unable to load AegisBot telemetry",
        onRetry: actions?.onRefresh,
        renderData: (summary) => {
          const states = hass?.states ?? {};
          const series = summary.sensors.slice(0, 8).map((s, idx) => ({
            label: s.name || s.entity_id.split(".")[1] || `S${idx + 1}`,
            value: Number.isFinite(Number(states[s.entity_id]?.state))
              ? Number(states[s.entity_id]?.state)
              : idx + 1,
          }));
          const donutSegments = [
            { label: "Healthy", value: summary.online },
            { label: "Unavailable", value: summary.unavailable },
          ];
          return html`
            <div class="ab-kpi-grid">
              ${renderBentoKpiCard({
                label: "Bot Health",
                value: fmtPercent(summary.healthPct, { maximumFractionDigits: 0 }),
                delta: `${fmtNumber(summary.online)}/${fmtNumber(summary.total)} active`,
                deltaTone: summary.healthPct >= 0.8 ? "pos" : summary.healthPct >= 0.5 ? "warn" : "neg",
              })}
              ${renderBentoKpiCard({
                label: "Total Entities",
                value: fmtNumber(summary.total),
                delta: `${fmtNumber(summary.platformCounts.length)} domains`,
                deltaTone: "accent",
              })}
              ${renderBentoKpiCard({
                label: "Controls",
                value: fmtNumber(summary.controlsCount),
                delta: "Switch/Btn",
                deltaTone: "accent",
              })}
              ${renderBentoKpiCard({
                label: "Last Activity",
                value: summary.lastUpdated ? fmtRelative(summary.lastUpdated) : "Pending",
                delta: `${fmtNumber(summary.unavailable)} unavailable`,
                deltaTone: summary.unavailable === 0 ? "pos" : "warn",
              })}
            </div>

            <div class="ab-split-grid">
              <div class="ab-card">
                <h3 class="ab-section-title">Telemetry Profile</h3>
                ${series.length > 1
                  ? renderAreaTimeChartSvg(series, { height: 150 })
                  : html`<p class="ab-muted">Waiting for numeric sensor readings.</p>`}
              </div>
              <div class="ab-card">
                <h3 class="ab-section-title">Entity Availability</h3>
                ${renderDonutChartSvg(donutSegments, { size: 132, centerLabel: "Active" })}
              </div>
            </div>

            <div class="ab-card">
              <h3 class="ab-section-title">Platform Distribution</h3>
              ${renderBarComparison(summary.platformCounts)}
            </div>

            ${actions
              ? html`
                  <div class="ab-card">
                    <h3 class="ab-section-title">Telegram Dispatch & Actions</h3>
                    <div class="ab-form-grid">
                      <label class="ab-field">
                        <span class="ab-label">Target Chat ID</span>
                        <input
                          class="ab-input"
                          type="text"
                          placeholder="e.g. 123456789"
                          .value=${actions.chatId}
                          @input=${(e: Event) => actions.onChatIdChange((e.target as HTMLInputElement).value)}
                        />
                      </label>
                      <label class="ab-field">
                        <span class="ab-label">Message</span>
                        <input
                          class="ab-input"
                          type="text"
                          placeholder="Send alert via AegisBot"
                          .value=${actions.draftMessage}
                          @input=${(e: Event) => actions.onDraftChange((e.target as HTMLInputElement).value)}
                        />
                      </label>
                    </div>
                    <div class="ab-actions-row">
                      <button
                        class="ab-btn ab-btn-primary"
                        ?disabled=${!actions.chatId.trim() || !actions.draftMessage.trim()}
                        @click=${() =>
                          actions.onCallService("aegisbot", "send_message", {
                            target: actions.chatId.trim(),
                            message: actions.draftMessage.trim(),
                          })}
                      >
                        Send Message
                      </button>
                      <button
                        class="ab-btn"
                        ?disabled=${!actions.chatId.trim()}
                        @click=${() =>
                          actions.onCallService("aegisbot", "send_chat_action", {
                            target: actions.chatId.trim(),
                            action: "typing",
                          })}
                      >
                        Send Typing
                      </button>
                      <button class="ab-btn" @click=${actions.onRefresh}>Refresh Telemetry</button>
                    </div>
                    ${actions.actionStatus
                      ? html`<p
                          class="ab-feedback ${actions.actionError ? "ab-feedback-err" : ""}"
                          role=${actions.actionError ? "alert" : "status"}
                          aria-live=${actions.actionError ? "assertive" : "polite"}
                        >
                          ${actions.actionStatus}
                        </p>`
                      : nothing}
                  </div>
                `
              : nothing}

            <div class="ab-card">
              <h3 class="ab-section-title">Entity Diagnostics (${fmtNumber(summary.total)})</h3>
              <div class="ab-entity-list">
                ${summary.entities.slice(0, 12).map((ent) => {
                  const st = states[ent.entity_id];
                  const val = st?.state ?? "unknown";
                  const isBad = val === "unavailable" || val === "unknown";
                  return html`
                    <div class="ab-entity-row">
                      <div class="ab-entity-meta">
                        <span class="ab-entity-name">${st?.attributes?.friendly_name || ent.name || ent.entity_id}</span>
                        <span class="ab-entity-id">${ent.entity_id}</span>
                      </div>
                      <div class="ab-entity-val">
                        ${renderStatusPill(val, isBad ? "warn" : "pos")}
                        ${actions && ent.entity_id.startsWith("switch.")
                          ? html`<button
                              class="ab-btn"
                              aria-label="Toggle ${st?.attributes?.friendly_name || ent.name || ent.entity_id}"
                              @click=${() => actions.onCallService("switch", "toggle", { entity_id: ent.entity_id })}
                            >
                              Toggle
                            </button>`
                          : actions && ent.entity_id.startsWith("button.")
                            ? html`<button
                                class="ab-btn"
                                aria-label="Press ${st?.attributes?.friendly_name || ent.name || ent.entity_id}"
                                @click=${() => actions.onCallService("button", "press", { entity_id: ent.entity_id })}
                              >
                                Press
                              </button>`
                            : nothing}
                      </div>
                    </div>
                  `;
                })}
              </div>
            </div>
          `;
        },
      })}
    </div>
  `;
}
