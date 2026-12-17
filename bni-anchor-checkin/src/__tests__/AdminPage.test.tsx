import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import AdminPage from "../pages/AdminPage";

vi.mock("../chapterContext", () => ({
  useChapter: () => ({
    isClientMode: false,
    isAuthenticated: true,
    authReady: true,
    isAnchorMode: true,
    chapter: { id: 1, tag: "anchor", displayName: "BNI Anchor" },
    chapterTag: "anchor",
    chapterId: 1,
    adminHref: (path: string) => path,
    logout: vi.fn(),
  }),
}));

vi.mock("../api", () => ({
  getCurrentEvent: vi.fn().mockResolvedValue(null),
}));

vi.mock("../components/QRGeneratorPanel", () => ({
  QRGeneratorPanel: () => <div>QR generator panel</div>,
}));
vi.mock("../components/AdminManualEntryPanel", () => ({
  AdminManualEntryPanel: () => <div>Manual entry panel</div>,
}));
vi.mock("../components/EventManagementPanel", () => ({
  EventManagementPanel: () => <div>Event management panel</div>,
}));
vi.mock("../components/StrategicPlanningPanel", () => ({
  StrategicPlanningPanel: () => <div>Strategic planning panel</div>,
}));
vi.mock("../components/ChapterPasswordPanel", () => ({
  ChapterPasswordPanel: () => <div>Chapter password panel</div>,
}));
vi.mock("../components/TrafficLightPanel", () => ({
  TrafficLightPanel: () => <div>Traffic light panel</div>,
}));
vi.mock("../components/AnchorOnlyNotice", () => ({
  AnchorOnlyNotice: () => null,
}));
vi.mock("../components/AppVersionFooter", () => ({
  AppVersionFooter: () => null,
}));
vi.mock("../components/ClientAdminLoginPanel", () => ({
  ClientAdminLoginPanel: () => null,
}));

describe("AdminPage return navigation", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it.each([
    ["活動管理", "Event management panel"],
    ["Strategic Seating", "Strategic planning panel"],
    ["新增活動和二維碼", "QR generator panel"],
    ["手動輸入", "Manual entry panel"],
    ["會員紅綠燈", "Traffic light panel"],
    ["Chapter 密碼", "Chapter password panel"],
  ])("returns to the admin home from %s using the header link", async (label, panel) => {
    render(
      <MemoryRouter initialEntries={["/admin"]}>
        <AdminPage />
      </MemoryRouter>
    );
    await screen.findByText("未設定");
    fireEvent.click(screen.getByText(label, { exact: true }));
    expect(screen.getByText(panel)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("link", { name: "← 返回首頁" }));

    expect(await screen.findByRole("heading", { name: "選擇功能" })).toBeInTheDocument();
    expect(screen.queryByText(panel)).not.toBeInTheDocument();
  });

  it("returns to the admin home after opening a panel through its URL", async () => {
    render(
      <MemoryRouter initialEntries={["/admin?view=generate"]}>
        <AdminPage />
      </MemoryRouter>
    );
    expect(await screen.findByText("QR generator panel")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("link", { name: "← 返回首頁" }));

    expect(await screen.findByRole("heading", { name: "選擇功能" })).toBeInTheDocument();
    expect(screen.queryByText("QR generator panel")).not.toBeInTheDocument();
  });

  it("returns from the traffic light panel using the lower back button", async () => {
    render(
      <MemoryRouter initialEntries={["/admin?view=traffic-light"]}>
        <AdminPage />
      </MemoryRouter>
    );
    await screen.findByText("Traffic light panel");
    fireEvent.click(screen.getByRole("button", { name: "← 返回管理首頁" }));
    expect(await screen.findByRole("heading", { name: "選擇功能" })).toBeInTheDocument();
    expect(screen.queryByText("Traffic light panel")).not.toBeInTheDocument();
  });
});
