import { describe, expect, it } from "vitest";
import { resolveInitialPanelRoute, type HaRepoMeta } from "@faserf/ha-ui";
import { renderCustomView } from "./views/custom-view";

const mockMeta = {
  name: "AegisBot",
  domain: "aegisbot",
  version: "10.0.0",
  readmeSections: [],
  panelConfig: { customSubpage: { label: "AegisBot Command" } },
} as unknown as HaRepoMeta;

describe("ha-aegisbot", () => {
  it("resolves initial panel route", () => {
    expect(resolveInitialPanelRoute({ startTab: "overview" }, "")).toEqual({
      tab: "overview",
      sysTab: "config",
    });
  });

  it("renders empty state via renderAsyncView when no entities loaded", () => {
    const tpl = renderCustomView(mockMeta, undefined, {
      entities: [],
      devices: {},
      query: "",
      platformFilter: "all",
      expandedEntityIds: {},
    });
    expect(tpl.values.length).toBeGreaterThan(0);
  });

  it("renders ready flagship panel when entities exist", () => {
    const hass = {
      states: {
        "binary_sensor.aegisbot_connected": { entity_id: "binary_sensor.aegisbot_connected", state: "on", attributes: { friendly_name: "Connected" } },
        "switch.aegisbot_alerts": { entity_id: "switch.aegisbot_alerts", state: "on", attributes: { friendly_name: "Alerts" } },
      },
    };
    const tpl = renderCustomView(mockMeta, hass as never, {
      entities: [
        { entity_id: "binary_sensor.aegisbot_connected", name: "Connected" },
        { entity_id: "switch.aegisbot_alerts", name: "Alerts" },
      ] as never,
      devices: {},
      query: "",
      platformFilter: "all",
      expandedEntityIds: {},
    });
    expect(tpl.values.length).toBeGreaterThan(0);
  });
});
