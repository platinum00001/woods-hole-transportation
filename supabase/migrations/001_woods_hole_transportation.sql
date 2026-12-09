
create schema if not exists woods_hole_transportation;
revoke all on schema woods_hole_transportation from public;
grant usage on schema woods_hole_transportation to anon;

create table woods_hole_transportation.ride_requests (
  id            uuid primary key default gen_random_uuid(),
  created_at    timestamptz not null default now(),
  status        text not null default 'new' check (status in ('new','contacted','confirmed','completed','cancelled','spam')),
  service_type  text not null check (service_type in ('ferry','airport','local','courier','other')),
  name          text not null check (char_length(name) between 1 and 120),
  phone         text not null check (char_length(phone) between 7 and 30),
  email         text check (email is null or (char_length(email) <= 200 and email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$')),
  pickup_location  text not null check (char_length(pickup_location) between 1 and 300),
  dropoff_location text not null check (char_length(dropoff_location) between 1 and 300),
  pickup_date   date,
  pickup_time   text check (pickup_time is null or char_length(pickup_time) <= 40),
  passengers    smallint check (passengers is null or passengers between 1 and 30),
  bags          smallint check (bags is null or bags between 0 and 60),
  ferry_or_flight text check (ferry_or_flight is null or char_length(ferry_or_flight) <= 120),
  notes         text check (notes is null or char_length(notes) <= 3000),
  source_page   text check (source_page is null or char_length(source_page) <= 200),
  client_hash   text,
  admin_notes   text
);
comment on table woods_hole_transportation.ride_requests is 'Public ride/courier requests from the Woods Hole Transportation website. Anon may INSERT only; read via dashboard/service role.';
create index ride_requests_created_idx on woods_hole_transportation.ride_requests (created_at desc);
create index ride_requests_hash_idx on woods_hole_transportation.ride_requests (client_hash, created_at desc);

alter table woods_hole_transportation.ride_requests enable row level security;
revoke all on woods_hole_transportation.ride_requests from public, anon, authenticated;
grant insert on woods_hole_transportation.ride_requests to anon;

create policy "anon can insert new ride requests" on woods_hole_transportation.ride_requests
  for insert to anon
  with check (status = 'new' and admin_notes is null);

-- spam guard: max 8 requests/hour per hashed client, 120/hour overall (counts as definer because anon cannot select)
create or replace function woods_hole_transportation.ride_requests_rate_limit()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.client_hash is not null and (select count(*) from woods_hole_transportation.ride_requests
       where client_hash = new.client_hash and created_at > now() - interval '1 hour') >= 8 then
    raise exception 'Too many requests from this connection. Please call us instead.' using errcode = '54000';
  end if;
  if (select count(*) from woods_hole_transportation.ride_requests where created_at > now() - interval '1 hour') >= 120 then
    raise exception 'We are receiving a lot of requests. Please call us instead.' using errcode = '54000';
  end if;
  return new;
end $$;
revoke all on function woods_hole_transportation.ride_requests_rate_limit() from public, anon, authenticated;
create trigger ride_requests_rate_limit before insert on woods_hole_transportation.ride_requests
  for each row execute function woods_hole_transportation.ride_requests_rate_limit();
