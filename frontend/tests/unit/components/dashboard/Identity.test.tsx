import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { CheckIcon } from "lucide-react";
import { describe, expect, it, vi } from "vitest";

import { Money } from "@/components/dashboard/common/Money";
import { Segmented } from "@/components/dashboard/common/Segmented";
import { StateBadge } from "@/components/dashboard/common/StateBadge";
import { CustomerStatusBadge } from "@/components/dashboard/customers/CustomerStatusBadge";
import { CollectionStatusBadge, OrderStatusBadge } from "@/components/dashboard/orders/OrderBadges";
import { BarList, shareOf } from "@/components/dashboard/overview/BarList";
import { KpiTile } from "@/components/dashboard/reports/KpiTile";
import { SeasonStatusBadge } from "@/components/dashboard/seasons/SeasonStatusBadge";

// D116: the dashboard's shared pieces in the BelGomla identity (DESIGN.md).

describe("Segmented", () => {
  const options = [
    { value: "week", label: "آخر 7 أيام" },
    { value: "month", label: "آخر 30 يومًا" },
    { value: "year", label: "هذه السنة", disabled: true },
  ] as const;

  it("D116 presses the chosen pill only, in a labelled group", () => {
    render(<Segmented label="الفترة" options={options} value="month" onChange={vi.fn()} />);

    const group = screen.getByRole("group", { name: "الفترة" });
    expect(within(group).getByRole("button", { name: "آخر 30 يومًا" })).toHaveAttribute("aria-pressed", "true");
    expect(within(group).getByRole("button", { name: "آخر 7 أيام" })).toHaveAttribute("aria-pressed", "false");
  });

  it("presses nothing when the value matches no option (a custom range)", () => {
    render(<Segmented label="الفترة" options={options} value={null} onChange={vi.fn()} />);

    expect(screen.queryByRole("button", { pressed: true })).not.toBeInTheDocument();
  });

  it("reports the picked option and ignores a disabled one", async () => {
    const onChange = vi.fn();
    const user = userEvent.setup();
    render(<Segmented label="الفترة" options={options} value="month" onChange={onChange} />);

    await user.click(screen.getByRole("button", { name: "آخر 7 أيام" }));
    await user.click(screen.getByRole("button", { name: "هذه السنة" }));

    expect(onChange).toHaveBeenCalledTimes(1);
    expect(onChange).toHaveBeenCalledWith("week");
  });
});

describe("StateBadge", () => {
  it("D116 says the state in words with its icon, on the tone's wash", () => {
    render(
      <StateBadge tone="good" icon={CheckIcon} data-testid="badge">
        اتوصل
      </StateBadge>,
    );

    const badge = screen.getByTestId("badge");
    expect(badge).toHaveTextContent("اتوصل");
    expect(badge).toHaveAttribute("data-tone", "good");
    expect(badge.querySelector("svg")).toHaveAttribute("aria-hidden", "true");
  });

  it.each([
    ["pending", "new"],
    ["confirmed", "neutral"],
    ["preparing", "neutral"],
    ["out_for_delivery", "moving"],
    ["delivered", "good"],
    ["cancelled", "danger"],
  ] as const)("D116 shows a %s order as the %s tone", (status, tone) => {
    render(<OrderStatusBadge status={status} />);

    expect(screen.getByTestId("order-status")).toHaveAttribute("data-tone", tone);
  });

  it.each([
    ["unpaid", "danger"],
    ["partially_collected", "warning"],
    ["collected", "good"],
  ] as const)("D116 shows a %s order's collection as the %s tone", (status, tone) => {
    render(<CollectionStatusBadge status={status} />);

    expect(screen.getByTestId("collection-status")).toHaveAttribute("data-tone", tone);
  });

  it.each([
    ["active", "good"],
    ["invited", "neutral"],
    ["pending_approval", "warning"],
    ["pending_verification", "warning"],
    ["blocked", "danger"],
  ] as const)("D116 shows a %s customer as the %s tone", (status, tone) => {
    render(<CustomerStatusBadge status={status} />);

    expect(screen.getByText(/./, { selector: "[data-slot=badge]" })).toHaveAttribute("data-tone", tone);
  });

  it.each([
    ["upcoming", "neutral"],
    ["current", "good"],
    ["ended", "done"],
  ] as const)("D116 shows an %s season as the %s tone", (status, tone) => {
    render(
      <SeasonStatusBadge status={status} data-testid="season">
        موسم
      </SeasonStatusBadge>,
    );

    expect(screen.getByTestId("season")).toHaveAttribute("data-tone", tone);
  });
});

describe("BarList", () => {
  const items = [
    { key: "a", label: "كتب", value: 300, display: "300" },
    { key: "b", label: "أدوات", value: 600, display: "600" },
    { key: "c", label: "ملغي", value: 900, display: "900", muted: true },
  ];

  it("D116 leads with the largest item that is part of the story, the rest in context", () => {
    render(<BarList items={items} label="الأقسام" testId="bars" />);

    const leading = document.querySelectorAll("[data-leading]");
    expect(leading).toHaveLength(1);
    expect(screen.getByTestId("bars-b").contains(leading[0] ?? null)).toBe(true);
  });

  it("D116 writes each item's share of the whole only when asked", () => {
    const { rerender } = render(<BarList items={items} label="الأقسام" testId="bars" />);

    expect(screen.queryByText("50%")).not.toBeInTheDocument();

    rerender(<BarList items={items} label="الأقسام" testId="bars" share />);

    // 900 of 300 + 600 + 900 = 1,800 → 50%; 300 of 1,800 → 16.7%
    expect(screen.getByTestId("bars-c")).toHaveTextContent("50%");
    expect(screen.getByTestId("bars-a")).toHaveTextContent("16.7%");
  });

  it("writes no share when the list sums to zero", () => {
    expect(shareOf(0, 0)).toBe("");
    expect(shareOf(1, 3)).toBe("33.3%");
  });
});

describe("Money", () => {
  it("D116 sets a standalone figure with proportional digits and the same text", () => {
    render(<Money value="1250.50" figure />);

    const figure = screen.getByText("1,250.50", { exact: false });
    expect(figure).toHaveTextContent("1,250.50 ج.م");
    expect(figure).toHaveClass("proportional-nums");
    expect(figure).not.toHaveClass("tabular-nums");
  });

  it("keeps a zero figure in Ink, unlike a zero in a table", () => {
    render(
      <>
        <Money value="0.00" figure className="figure" />
        <Money value="0.00" className="cell" />
      </>,
    );

    expect(document.querySelector(".figure")).not.toHaveClass("text-muted-foreground");
    expect(document.querySelector(".cell")).toHaveClass("text-muted-foreground");
  });
});

describe("KpiTile", () => {
  it.each([
    ["a rise in sales", 12.5, true, "good"],
    ["a rise in returns", 12.5, false, "bad"],
    ["a fall in returns", -4, false, "good"],
    ["no change", 0, true, "flat"],
  ] as const)("D116 reads %s as %s news", (_case, delta, upIsGood, tone) => {
    render(<KpiTile label="صافي المبيعات" value="1,000.00" delta={delta} upIsGood={upIsGood} testId="kpi" />);

    expect(screen.getByTestId("kpi-delta")).toHaveAttribute("data-tone", tone);
  });
});
