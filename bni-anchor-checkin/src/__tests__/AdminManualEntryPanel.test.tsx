import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { AdminManualEntryPanel } from "../components/AdminManualEntryPanel";
import { checkIn, getReportData } from "../api";

vi.mock("../api", () => ({
  getCurrentEvent: vi.fn().mockResolvedValue({ id: 17, name: "Meeting", date: "2026-12-17" }),
  getMembers: vi.fn().mockResolvedValue({ members: [
    { name: "Alice Chan", domain: "Design" },
    { name: "陳大文", domain: "Accounting" },
  ] }),
  getGuests: vi.fn().mockResolvedValue({ guests: [{ name: "Alice Chan", profession: "Sales" }] }),
  getObservers: vi.fn().mockResolvedValue({ observers: [
    { id: 3, name: "Observer", profession: "Consulting", attended: true },
  ] }),
  getReportData: vi.fn(),
  checkIn: vi.fn(),
  logAttendance: vi.fn().mockResolvedValue({ status: "success" }),
  createGuest: vi.fn(), createObserver: vi.fn(), deleteGuest: vi.fn(), deleteObserver: vi.fn(),
}));

const onNotify = vi.fn();

describe("Admin manual batch check-in", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(getReportData).mockResolvedValue({
      eventId: 17, eventName: "Meeting", eventDate: "2026-12-17", onTimeCutoff: "07:00",
      attendees: [{ memberName: "alice chan", status: "on-time", role: "MEMBER" }], absentees: [],
    });
    vi.mocked(checkIn).mockResolvedValue({ status: "success", message: "ok" });
  });

  it("disables checked-in members and attended observers without disabling a guest with the same name", async () => {
    render(<AdminManualEntryPanel onNotify={onNotify} />);
    expect(await screen.findByRole("checkbox", { name: "Alice Chan 已簽到" })).toBeDisabled();
    expect(screen.getByRole("checkbox", { name: "Observer 已簽到" })).toBeDisabled();
    expect(screen.getByRole("checkbox", { name: "Alice Chan 未選" })).toBeEnabled();
    expect(getReportData).toHaveBeenCalledWith(17);
  });

  it("filters names in English and Chinese while preserving selection across searches", async () => {
    render(<AdminManualEntryPanel onNotify={onNotify} />);
    await screen.findByRole("checkbox", { name: "陳大文 未選" });
    const search = screen.getByRole("searchbox", { name: "搜尋姓名 Search name" });
    fireEvent.change(search, { target: { value: "陳" } });
    expect(screen.queryByText("Alice Chan")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("checkbox", { name: "陳大文 未選" }));
    fireEvent.change(search, { target: { value: " ALICE " } });
    expect(screen.getAllByText("Alice Chan")).toHaveLength(2);
    fireEvent.change(search, { target: { value: "" } });
    expect(screen.getByRole("checkbox", { name: "陳大文 已選" })).toBeChecked();
  });

  it("refreshes attendance after submitting and disables the newly checked-in person", async () => {
    render(<AdminManualEntryPanel onNotify={onNotify} />);
    fireEvent.click(await screen.findByRole("checkbox", { name: "陳大文 未選" }));
    vi.mocked(getReportData).mockResolvedValue({
      eventId: 17, eventName: "Meeting", eventDate: "2026-12-17", onTimeCutoff: "07:00",
      attendees: [{ memberName: "陳大文", status: "on-time", role: "MEMBER" }], absentees: [],
    });
    fireEvent.click(screen.getByRole("button", { name: /批量簽到/ }));
    expect(await screen.findByRole("checkbox", { name: "陳大文 已簽到" })).toBeDisabled();
    expect(checkIn).toHaveBeenCalledTimes(1);
  });

  it("reports an unsuccessful API response as a failure", async () => {
    vi.mocked(checkIn).mockResolvedValue({ status: "error", message: "Rejected" });
    render(<AdminManualEntryPanel onNotify={onNotify} />);
    fireEvent.click(await screen.findByRole("checkbox", { name: "陳大文 未選" }));
    fireEvent.click(screen.getByRole("button", { name: /批量簽到/ }));
    await waitFor(() => expect(onNotify).toHaveBeenCalledWith(expect.stringContaining("失敗 1 位"), "info"));
  });
});
