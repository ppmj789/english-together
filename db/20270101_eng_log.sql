-- 미지의 영어: 교환일기·프리톡·표현 제안·단어·읽은 장을 한 표에 담음.
-- 새 표만 만들고 기존 eng_* 표와 기록은 건드리지 않음. 되돌리려면: drop table public.eng_log;
create table if not exists public.eng_log (
  id         text primary key check (char_length(id) between 1 and 60),
  kind       text not null check (kind in ('diary','talk','idea','word','read')),
  phone4     text not null references public.eng_member(phone4) on delete cascade,
  data       jsonb not null default '{}'::jsonb check (jsonb_typeof(data) = 'object' and char_length(data::text) <= 6000),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists eng_log_phone4_idx on public.eng_log (phone4);

alter table public.eng_log enable row level security;
create policy eng_log_s on public.eng_log for select using (true);
create policy eng_log_i on public.eng_log for insert with check (true);
create policy eng_log_u on public.eng_log for update using (true) with check (true);
-- 일기는 앱에서 지우지 않으므로 지우기를 막아 둠
create policy eng_log_d on public.eng_log for delete using (kind in ('talk','idea','word','read'));

revoke all on public.eng_log from anon, authenticated;
grant select, insert, update, delete on public.eng_log to anon, authenticated;
