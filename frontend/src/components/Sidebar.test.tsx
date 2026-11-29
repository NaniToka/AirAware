import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Sidebar } from "./Sidebar";

describe("Sidebar navigation accessibility", () => {
  it("renders primary landmark with active aria-current and handles section clicks", () => {
    const onSelect = vi.fn();
    render(
      <Sidebar
        activeSection="daily-planner"
        onSelect={onSelect}
        language="en"
        mobileOpen={false}
        onToggleMobile={vi.fn()}
      />
    );

    const nav = screen.getByRole("navigation", { name: /Primary/i });
    expect(nav).toBeInTheDocument();

    const activeBtn = screen.getByRole("button", { name: /Daily Planner/i });
    expect(activeBtn).toHaveAttribute("aria-current", "page");

    const assistantBtn = screen.getByRole("button", { name: /AI Assistant/i });
    expect(assistantBtn).not.toHaveAttribute("aria-current");
    fireEvent.click(assistantBtn);
    expect(onSelect).toHaveBeenCalledWith("assistant");
  });
});
