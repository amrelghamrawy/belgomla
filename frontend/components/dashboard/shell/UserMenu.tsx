"use client";

import { ExternalLinkIcon, LogOutIcon } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import type { TenantUser } from "@/lib/api/types";
import { useLogout } from "@/lib/auth/session";
import { ar } from "@/lib/copy/ar";

/** Who is logged in (D116: an Ink disc with their initial in Paper), a link to the storefront, and logout. */
export function UserMenu({ user }: { user: TenantUser }) {
  const logout = useLogout("dashboard");

  return (
    <DropdownMenu dir="rtl">
      <DropdownMenuTrigger asChild>
        <Button
          size="icon"
          variant="ghost"
          className="bg-foreground text-paper hover:bg-foreground/90 hover:text-paper aria-expanded:bg-foreground aria-expanded:text-paper size-10 rounded-full text-base font-semibold"
          aria-label={ar.dashboard.userMenu}
        >
          <span aria-hidden>{user.name.slice(0, 1)}</span>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-60">
        <DropdownMenuLabel className="flex flex-col gap-0.5">
          <span data-testid="user-name">{user.name}</span>
          <bdi className="text-muted-foreground text-xs font-normal">{user.email}</bdi>
        </DropdownMenuLabel>
        <DropdownMenuSeparator />
        <DropdownMenuItem asChild>
          <a href="/" target="_blank" rel="noreferrer">
            <ExternalLinkIcon />
            {ar.dashboard.viewStore}
          </a>
        </DropdownMenuItem>
        <DropdownMenuItem disabled={logout.isPending} onSelect={() => logout.mutate()}>
          <LogOutIcon />
          {ar.auth.logout}
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
