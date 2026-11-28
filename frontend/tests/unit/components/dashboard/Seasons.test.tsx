import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ReactElement } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { SalesTab } from "@/components/dashboard/reports/SalesTab";
import { SeasonTab } from "@/components/dashboard/reports/SeasonTab";
import { SeasonsPage } from "@/components/dashboard/seasons/SeasonsPage";
import type { Season, SeasonFigures, SeasonReport } from "@/lib/api/types";
import { cairoToday } from "@/lib/dashboard/report-range";

import { signedInAs } from "../../dashboard-fixtures";
import { callsTo, envelopeError, json, stubApi } from "../../http";
import { renderWithQuery as renderBare, router } from "../../render";

function renderWithQuery(ui: ReactElement, role: "owner" | "accountant" = "owner") {
  return renderBare(ui, signedInAs(role));
}

beforeEach(() => {
  router.replace.mockClear();
});

function season(overrides: Partial<Season> = {}): Season {
  return {
    id: 2,
    name: "موسم 2026",
    starts_on: "2026-08-01",
    ends_on: null,
    effective_ends_on: null,
    status: "current",
    status_label: "الموسم الحالي",
    ...overrides,
  };
}

const lastSeason = season({
  id: 1,
  name: "موسم 2025",
  starts_on: "2025-08-01",
  effective_ends_on: "2026-07-31",
  status: "ended",
  status_label: "انتهى",
});

function figures(overrides: Partial<SeasonFigures> = {}): SeasonFigures {
  return {
    orders: 3,
    gross: "1700.00",
    discounts: "100.00",
    returns: "200.00",
    net: "1400.00",
    average_order: "533.33",
    return_rate: "11.76",
    cost_of_goods: "840.00",
    gross_profit: "560.00",
    expenses: "150.00",
    net_profit: "410.00",
    net_margin: "29.29",
    collected: "700.00",
    collection_rate: "50.00",
    customers: 3,
    new_customers: 1,
    ...overrides,
  };
}

function seasonReport(overrides: Partial<SeasonReport> = {}): SeasonReport {
  return {
    season: season(),
    from: "2026-08-01",
    to: "2026-11-21",
    days: 113,
    generated_at: "2026-11-21T10:00:00Z",
    current: figures(),
    weeks: [
      { period_start: "2026-08-01", net: "100.00" },
      { period_start: "2026-08-08", net: "1300.00" },
    ],
    previous: {
      season: { id: 1, name: "موسم 2025" },
      from: "2025-08-01",
      to: "2025-11-21",
      figures: figures({ net: "1000.00", orders: 2, returns: "100.00", customers: 4 }),
      weeks: [{ period_start: "2025-08-02", net: "400.00" }],
    },
    top_products: [
      {
        sku_id: 7,
        product_id: 3,
        product_name: "كتاب الأضواء",
        sku_code: "BK-1",
        sku_name: null,
        quantity_base: 16,
        revenue: "1400.00",
        return_rate: "12.50",
      },
    ],
    top_customers: [
      {
        customer: { id: 5, name: "مكتبة الأمل", phone: "+201000000001" },
        orders: 1,
        revenue: "800.00",
        outstanding: "100.00",
      },
    ],
    ...overrides,
  };
}

const seasonsOff = { "GET /api/dashboard/seasons/settings": json(200, { data: { enabled: false } }) };
const seasonsOn = { "GET /api/dashboard/seasons/settings": json(200, { data: { enabled: true } }) };

describe("SeasonsPage (D114)", () => {
  it("lists the seasons with their status and the day an open season ends", async () => {
    stubApi({ "GET /api/dashboard/seasons": json(200, { data: [season(), lastSeason] }), ...seasonsOn });

    renderWithQuery(<SeasonsPage />);

    expect(await screen.findByTestId("season-2-status")).toHaveTextContent("الموسم الحالي");
    expect(screen.getByTestId("season-2-range")).toHaveTextContent("مستمر (مفتوح)");
    expect(screen.getByTestId("season-1-status")).toHaveTextContent("انتهى");
    expect(screen.getByTestId("season-1-range")).toHaveTextContent("1 أغسطس 2025 – 31 يوليو 2026");
  });

  it("says there are no seasons yet", async () => {
    stubApi({ "GET /api/dashboard/seasons": json(200, { data: [] }), ...seasonsOn });

    renderWithQuery(<SeasonsPage />);

    expect(await screen.findByText(/لا توجد مواسم بعد/)).toBeInTheDocument();
  });

  it("D114 a adds a season without an end", async () => {
    const fetchMock = stubApi({
      "GET /api/dashboard/seasons": json(200, { data: [] }),
      ...seasonsOn,
      "POST /api/dashboard/seasons": json(201, { data: season() }),
    });
    const user = userEvent.setup();
    renderWithQuery(<SeasonsPage />);
    const form = await screen.findByRole("form", { name: "إضافة موسم" });

    await user.type(within(form).getByLabelText("اسم الموسم"), " موسم 2026 ");
    await user.type(within(form).getByLabelText("يبدأ في"), "2026-08-01");
    await user.click(within(form).getByRole("button", { name: "إضافة موسم" }));

    await waitFor(() => expect(callsTo(fetchMock, "POST /api/dashboard/seasons")).toHaveLength(1));
    expect(callsTo(fetchMock, "POST /api/dashboard/seasons")[0]?.body).toEqual({
      name: "موسم 2026",
      starts_on: "2026-08-01",
      ends_on: null,
    });
  });

  it("requires a name and a start, and an end not before the start", async () => {
    const fetchMock = stubApi({ "GET /api/dashboard/seasons": json(200, { data: [] }), ...seasonsOn });
    const user = userEvent.setup();
    renderWithQuery(<SeasonsPage />);
    const form = await screen.findByRole("form", { name: "إضافة موسم" });

    await user.click(within(form).getByRole("button", { name: "إضافة موسم" }));
    expect(within(form).getAllByRole("alert")).toHaveLength(2);

    await user.type(within(form).getByLabelText("اسم الموسم"), "م");
    await user.type(within(form).getByLabelText("يبدأ في"), "2026-08-01");
    await user.type(within(form).getByLabelText("ينتهي في (اختياري)"), "2026-07-01");
    await user.click(within(form).getByRole("button", { name: "إضافة موسم" }));

    expect(within(form).getByRole("alert")).toHaveTextContent("تاريخ النهاية لا يكون قبل تاريخ البداية");
    expect(callsTo(fetchMock, "POST /api/dashboard/seasons")).toHaveLength(0);
  });

  it("D114 b shows an overlap under the day that runs into the other season", async () => {
    stubApi({
      "GET /api/dashboard/seasons": json(200, { data: [season()] }),
      ...seasonsOn,
      "PUT /api/dashboard/seasons/2": envelopeError(409, "season_overlap", "تتداخل هذه الفترة مع موسم «موسم 2027»", {
        ends_on: ["تتداخل هذه الفترة مع موسم «موسم 2027»"],
      }),
    });
    const user = userEvent.setup();
    renderWithQuery(<SeasonsPage />);
    const form = await screen.findByRole("form", { name: "موسم 2026" });

    await user.type(within(form).getByLabelText("ينتهي في (اختياري)"), "2027-09-01");
    await user.click(within(form).getByRole("button", { name: "حفظ" }));

    const alert = await within(form).findByRole("alert");
    expect(alert).toHaveTextContent("تتداخل هذه الفترة مع موسم «موسم 2027»");
    expect(within(form).getByLabelText("ينتهي في (اختياري)")).toHaveAttribute("aria-invalid", "true");
  });

  it("D114 d deletes a season after confirming", async () => {
    const fetchMock = stubApi({
      "GET /api/dashboard/seasons": json(200, { data: [season()] }),
      ...seasonsOn,
      "DELETE /api/dashboard/seasons/2": new Response(null, { status: 204 }),
    });
    const user = userEvent.setup();
    renderWithQuery(<SeasonsPage />);
    const form = await screen.findByRole("form", { name: "موسم 2026" });

    await user.click(within(form).getByRole("button", { name: "حذف" }));
    const dialog = await screen.findByRole("alertdialog");
    expect(dialog).toHaveTextContent("حذف «موسم 2026»؟");
    await user.click(within(dialog).getByRole("button", { name: "حذف" }));

    await waitFor(() => expect(callsTo(fetchMock, "DELETE /api/dashboard/seasons/2")).toHaveLength(1));
  });

  it("D114 h shows only the switch while seasons are off", async () => {
    const fetchMock = stubApi({ "GET /api/dashboard/seasons": json(200, { data: [season()] }), ...seasonsOff });

    renderWithQuery(<SeasonsPage />);

    expect(await screen.findByRole("switch", { name: "تفعيل المواسم" })).toHaveAttribute(
      "aria-checked",
      "false",
    );
    expect(screen.queryByRole("form")).not.toBeInTheDocument();
    expect(screen.queryByText("موسم 2026")).not.toBeInTheDocument();
    expect(callsTo(fetchMock, "GET /api/dashboard/seasons")).toHaveLength(0);
  });

  it("D114 h turns seasons on with the switch", async () => {
    const fetchMock = stubApi({
      "GET /api/dashboard/seasons": json(200, { data: [] }),
      ...seasonsOff,
      "PUT /api/dashboard/seasons/settings": json(200, { data: { enabled: true } }),
    });
    const user = userEvent.setup();
    renderWithQuery(<SeasonsPage />);
    const toggle = await screen.findByRole("switch", { name: "تفعيل المواسم" });

    expect(toggle).toHaveAttribute("aria-checked", "false");
    await user.click(toggle);

    await waitFor(() => expect(toggle).toHaveAttribute("aria-checked", "true"));
    expect(callsTo(fetchMock, "PUT /api/dashboard/seasons/settings")[0]?.body).toEqual({ enabled: true });
    expect(await screen.findByRole("form", { name: "إضافة موسم" })).toBeInTheDocument();
  });
});

describe("SeasonTab (D114 e)", () => {
  it("opens on the current season with its figures against the season before", async () => {
    stubApi({
      "GET /api/dashboard/seasons": json(200, { data: [season(), lastSeason] }),
      "GET /api/dashboard/reports/season/2": json(200, { data: seasonReport() }),
    });

    renderWithQuery(<SeasonTab query={{}} setQuery={vi.fn()} />);

    expect(await screen.findByTestId("season-net")).toHaveTextContent("1,400.00");
    // (1,400 − 1,000) ÷ 1,000 = +40%; returns 200 against 100 = +100%, bad news
    expect(screen.getByTestId("season-net-delta")).toHaveTextContent("+40%");
    expect(screen.getByTestId("season-returns-delta")).toHaveTextContent("+100%");
    expect(screen.getByTestId("season-returns-delta")).toHaveAttribute("data-tone", "bad");
    expect(screen.getByTestId("season-customers")).toHaveTextContent("3");
    expect(screen.getByText("منهم 1 جديد")).toBeInTheDocument();
    expect(screen.getByTestId("season-comparison")).toHaveTextContent("اليوم 113 من الموسم");
    expect(screen.getByTestId("season-comparison")).toHaveTextContent("مقارنة بنفس الفترة من «موسم 2025»");
    expect(within(screen.getByTestId("season-top-products")).getByText("كتاب الأضواء")).toBeInTheDocument();
    expect(
      within(screen.getByTestId("season-top-customers")).getByRole("link", { name: "مكتبة الأمل" }),
    ).toHaveAttribute("href", "/dashboard/customers/5");
  });

  it("opens the season in the URL and keeps a new pick there", async () => {
    const fetchMock = stubApi({
      "GET /api/dashboard/seasons": json(200, { data: [season(), lastSeason] }),
      "GET /api/dashboard/reports/season/1": json(200, { data: seasonReport({ season: lastSeason, previous: null }) }),
    });
    const setQuery = vi.fn();
    const user = userEvent.setup();

    renderWithQuery(<SeasonTab query={{ season_id: "1" }} setQuery={setQuery} />);

    expect(await screen.findByTestId("season-comparison")).toHaveTextContent("لا يوجد موسم سابق للمقارنة.");
    expect(screen.queryByTestId("season-net-delta")).not.toBeInTheDocument();
    expect(callsTo(fetchMock, "GET /api/dashboard/reports/season/1")).toHaveLength(1);
    await user.selectOptions(screen.getByLabelText("الموسم"), "2");
    expect(setQuery).toHaveBeenCalledWith({ season_id: "2" });
  });

  it("asks for a first season, with the link for whoever manages settings", async () => {
    stubApi({ "GET /api/dashboard/seasons": json(200, { data: [] }) });

    renderWithQuery(<SeasonTab query={{}} setQuery={vi.fn()} />);

    expect(await screen.findByText(/لم تُضف مواسم بعد/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "إدارة المواسم" })).toHaveAttribute("href", "/dashboard/seasons");
  });

  it("shows no link to manage seasons to a role without settings", async () => {
    stubApi({ "GET /api/dashboard/seasons": json(200, { data: [] }) });

    renderWithQuery(<SeasonTab query={{}} setQuery={vi.fn()} />, "accountant");

    expect(await screen.findByText(/لم تُضف مواسم بعد/)).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "إدارة المواسم" })).not.toBeInTheDocument();
  });

  it("says when a season has not started", async () => {
    const upcoming = season({ id: 3, starts_on: "2027-08-01", status: "upcoming", status_label: "لم يبدأ" });
    stubApi({
      "GET /api/dashboard/seasons": json(200, { data: [upcoming] }),
      "GET /api/dashboard/reports/season/3": json(200, {
        data: seasonReport({
          season: upcoming,
          days: 0,
          previous: null,
          weeks: [],
          top_products: [],
          top_customers: [],
        }),
      }),
    });

    renderWithQuery(<SeasonTab query={{}} setQuery={vi.fn()} />);

    expect(
      await screen.findByText("هذا الموسم لم يبدأ بعد، يبدأ في 1 أغسطس 2027.", { exact: false }),
    ).toBeInTheDocument();
  });
});

describe("«هذا الموسم» (D114 f h)", () => {
  const pickers = {
    "GET /api/dashboard/reports/sales-analytics": json(500, {}),
    "GET /api/dashboard/categories": json(200, { data: [] }),
    "GET /api/dashboard/customer-groups": json(200, { data: [] }),
  };

  it("is the current season, from its first day to today", async () => {
    stubApi({
      "GET /api/dashboard/seasons": json(200, { data: [season({ starts_on: "2020-01-15" })] }),
      ...seasonsOn,
      ...pickers,
    });
    const setQuery = vi.fn();
    const user = userEvent.setup();
    renderWithQuery(<SalesTab query={{}} setQuery={setQuery} />);

    await user.click(await screen.findByRole("button", { name: "هذا الموسم" }));

    expect(setQuery).toHaveBeenCalledWith({ from: "2020-01-15", to: cairoToday() });
  });

  it("is not offered while seasons are off", async () => {
    const fetchMock = stubApi({
      "GET /api/dashboard/seasons": json(200, { data: [season({ starts_on: "2020-01-15" })] }),
      ...seasonsOff,
      ...pickers,
    });
    renderWithQuery(<SalesTab query={{}} setQuery={vi.fn()} />);

    await waitFor(() => expect(callsTo(fetchMock, "GET /api/dashboard/seasons/settings")).toHaveLength(1));
    expect(screen.getByRole("button", { name: "هذا الشهر" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "هذا الموسم" })).not.toBeInTheDocument();
    expect(callsTo(fetchMock, "GET /api/dashboard/seasons")).toHaveLength(0);
  });

  it("is not offered between two seasons", async () => {
    const ended = season({ starts_on: "2020-01-15", effective_ends_on: "2020-06-30", status: "ended" });
    const fetchMock = stubApi({ "GET /api/dashboard/seasons": json(200, { data: [ended] }), ...seasonsOn, ...pickers });
    renderWithQuery(<SalesTab query={{}} setQuery={vi.fn()} />);

    await waitFor(() => expect(callsTo(fetchMock, "GET /api/dashboard/seasons")).toHaveLength(1));
    expect(screen.queryByRole("button", { name: "هذا الموسم" })).not.toBeInTheDocument();
  });
});
