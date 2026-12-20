-- AI BookVerse schema for Supabase PostgreSQL.
-- Run this entire file in Supabase SQL Editor.
create extension if not exists pgcrypto;

create table public.profiles (
 id uuid primary key references auth.users(id) on delete cascade,
 username text unique,
 full_name text,
 avatar_url text,
 bio text,
 role text not null default 'user' check (role in ('user','admin')),
 is_public boolean not null default true,
 preferred_language text default 'en',
 theme text default 'dark' check (theme in ('dark','light','system')),
 created_at timestamptz default now(),
 updated_at timestamptz default now()
);

create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
 insert into public.profiles(id, full_name, avatar_url)
 values (
  new.id,
  coalesce(new.raw_user_meta_data->>'full_name', new.raw_user_meta_data->>'name'),
  new.raw_user_meta_data->>'avatar_url'
 );
 return new;
end;
$$;

create trigger on_auth_user_created
after insert on auth.users
for each row execute procedure public.handle_new_user();

create table public.authors (
 id uuid primary key default gen_random_uuid(),
 name text not null,
 biography text,
 photo_url text,
 external_id text,
 created_at timestamptz default now()
);

create table public.genres (
 id uuid primary key default gen_random_uuid(),
 name text not null unique,
 description text
);

create table public.books (
 id uuid primary key default gen_random_uuid(),
 title text not null,
 description text,
 isbn_10 text,
 isbn_13 text,
 language_code text,
 first_publish_year integer,
 page_count integer,
 cover_url text,
 preview_url text,
 read_url text,
 source_provider text not null default 'manual',
 external_id text,
 availability text not null default 'metadata_only'
   check (availability in ('read_online','preview','borrow','external_link','metadata_only')),
 average_rating numeric(3,2) default 0,
 ratings_count integer default 0,
 created_at timestamptz default now(),
 updated_at timestamptz default now(),
 unique(source_provider, external_id)
);

create table public.book_authors (
 book_id uuid references public.books(id) on delete cascade,
 author_id uuid references public.authors(id) on delete cascade,
 primary key(book_id, author_id)
);
create table public.book_genres (
 book_id uuid references public.books(id) on delete cascade,
 genre_id uuid references public.genres(id) on delete cascade,
 primary key(book_id, genre_id)
);

create table public.user_books (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 book_id uuid not null references public.books(id) on delete cascade,
 status text not null default 'want_to_read'
   check(status in ('want_to_read','currently_reading','completed','paused','dropped')),
 added_at timestamptz default now(),
 completed_at timestamptz,
 unique(user_id,book_id)
);
create table public.reading_progress (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 book_id uuid not null references public.books(id) on delete cascade,
 current_page integer default 0,
 total_pages integer default 0,
 progress_percent numeric(5,2) default 0,
 last_read_at timestamptz default now(),
 unique(user_id,book_id)
);
create table public.reading_sessions (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 book_id uuid references public.books(id) on delete set null,
 started_at timestamptz default now(),
 ended_at timestamptz,
 duration_seconds integer default 0,
 pages_read integer default 0
);
create table public.bookmarks (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 book_id uuid not null references public.books(id) on delete cascade,
 page_number integer default 0,
 location_reference text,
 label text,
 created_at timestamptz default now()
);
create table public.highlights (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 book_id uuid not null references public.books(id) on delete cascade,
 highlighted_text text not null,
 page_number integer,
 color text default 'yellow',
 created_at timestamptz default now()
);
create table public.notes (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 book_id uuid references public.books(id) on delete set null,
 title text,
 content text not null,
 created_at timestamptz default now(),
 updated_at timestamptz default now()
);
create table public.likes (
 user_id uuid references public.profiles(id) on delete cascade,
 book_id uuid references public.books(id) on delete cascade,
 created_at timestamptz default now(),
 primary key(user_id,book_id)
);
create table public.follows (
 follower_id uuid references public.profiles(id) on delete cascade,
 following_id uuid references public.profiles(id) on delete cascade,
 created_at timestamptz default now(),
 primary key(follower_id,following_id),
 check(follower_id <> following_id)
);
create table public.pinned_books (
 user_id uuid references public.profiles(id) on delete cascade,
 book_id uuid references public.books(id) on delete cascade,
 position integer default 0,
 created_at timestamptz default now(),
 primary key(user_id,book_id)
);
create table public.reading_lists (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 title text not null,
 description text,
 is_public boolean default false,
 created_at timestamptz default now()
);
create table public.reading_list_books (
 list_id uuid references public.reading_lists(id) on delete cascade,
 book_id uuid references public.books(id) on delete cascade,
 position integer default 0,
 added_at timestamptz default now(),
 primary key(list_id,book_id)
);
create table public.reviews (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 book_id uuid not null references public.books(id) on delete cascade,
 rating integer not null check(rating between 1 and 5),
 review_text text,
 created_at timestamptz default now(),
 updated_at timestamptz default now(),
 unique(user_id,book_id)
);
create table public.ai_conversations (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 title text default 'New conversation',
 context_book_id uuid references public.books(id) on delete set null,
 created_at timestamptz default now(),
 updated_at timestamptz default now()
);
create table public.ai_messages (
 id uuid primary key default gen_random_uuid(),
 conversation_id uuid not null references public.ai_conversations(id) on delete cascade,
 role text not null check(role in ('user','assistant','system')),
 content text not null,
 model_name text,
 created_at timestamptz default now()
);
create table public.search_history (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 search_query text not null,
 search_type text default 'book',
 created_at timestamptz default now()
);
create table public.notifications (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references public.profiles(id) on delete cascade,
 title text not null,
 message text,
 notification_type text default 'general',
 is_read boolean default false,
 created_at timestamptz default now()
);
create table public.reports (
 id uuid primary key default gen_random_uuid(),
 reporter_id uuid not null references public.profiles(id) on delete cascade,
 reported_user_id uuid references public.profiles(id) on delete set null,
 review_id uuid references public.reviews(id) on delete cascade,
 reason text not null,
 details text,
 status text default 'pending' check(status in ('pending','reviewing','resolved','dismissed')),
 created_at timestamptz default now()
);

create index idx_books_title on public.books using gin(to_tsvector('english', title));
create index idx_user_books_user on public.user_books(user_id);
create index idx_progress_user on public.reading_progress(user_id);
create index idx_conversations_user on public.ai_conversations(user_id);
create index idx_messages_conversation on public.ai_messages(conversation_id);
create index idx_notifications_user on public.notifications(user_id,is_read);

create or replace function public.is_admin()
returns boolean language sql stable security definer set search_path = ''
as $$
 select exists(select 1 from public.profiles where id = (select auth.uid()) and role = 'admin');
$$;

-- RLS
do $$
declare t text;
begin
 foreach t in array array[
 'profiles','authors','genres','books','book_authors','book_genres',
 'user_books','reading_progress','reading_sessions','bookmarks','highlights',
 'notes','likes','follows','pinned_books','reading_lists','reading_list_books',
 'reviews','ai_conversations','ai_messages','search_history','notifications','reports'
 ] loop
  execute format('alter table public.%I enable row level security',t);
 end loop;
end $$;

create policy "profiles read public or self" on public.profiles for select
using(is_public or id=(select auth.uid()) or public.is_admin());
create policy "profiles update self" on public.profiles for update
using(id=(select auth.uid())) with check(id=(select auth.uid()));

create policy "catalog read" on public.books for select using(true);
create policy "catalog admin" on public.books for all using(public.is_admin()) with check(public.is_admin());
create policy "authors read" on public.authors for select using(true);
create policy "authors admin" on public.authors for all using(public.is_admin()) with check(public.is_admin());
create policy "genres read" on public.genres for select using(true);
create policy "genres admin" on public.genres for all using(public.is_admin()) with check(public.is_admin());
create policy "book authors read" on public.book_authors for select using(true);
create policy "book authors admin" on public.book_authors for all using(public.is_admin()) with check(public.is_admin());
create policy "book genres read" on public.book_genres for select using(true);
create policy "book genres admin" on public.book_genres for all using(public.is_admin()) with check(public.is_admin());

-- User-owned records
do $$
declare t text;
begin
 foreach t in array array[
 'user_books','reading_progress','reading_sessions','bookmarks','highlights',
 'notes','search_history','notifications','ai_conversations'
 ] loop
  execute format(
   'create policy %I on public.%I for all using(user_id=(select auth.uid())) with check(user_id=(select auth.uid()))',
   'owner access '||t,t
  );
 end loop;
end $$;

create policy "messages own conversation" on public.ai_messages for all
using(exists(select 1 from public.ai_conversations c where c.id=conversation_id and c.user_id=(select auth.uid())))
with check(exists(select 1 from public.ai_conversations c where c.id=conversation_id and c.user_id=(select auth.uid())));

create policy "likes public read" on public.likes for select using(true);
create policy "likes insert self" on public.likes for insert with check(user_id=(select auth.uid()));
create policy "likes delete self" on public.likes for delete using(user_id=(select auth.uid()));

create policy "follows public read" on public.follows for select using(true);
create policy "follows insert self" on public.follows for insert with check(follower_id=(select auth.uid()));
create policy "follows delete self" on public.follows for delete using(follower_id=(select auth.uid()));

create policy "pins public read" on public.pinned_books for select using(true);
create policy "pins own manage" on public.pinned_books for all using(user_id=(select auth.uid())) with check(user_id=(select auth.uid()));

create policy "lists visible" on public.reading_lists for select using(is_public or user_id=(select auth.uid()));
create policy "lists own manage" on public.reading_lists for all using(user_id=(select auth.uid())) with check(user_id=(select auth.uid()));

create policy "list items visible" on public.reading_list_books for select
using(exists(select 1 from public.reading_lists l where l.id=list_id and (l.is_public or l.user_id=(select auth.uid()))));
create policy "list items own manage" on public.reading_list_books for all
using(exists(select 1 from public.reading_lists l where l.id=list_id and l.user_id=(select auth.uid())))
with check(exists(select 1 from public.reading_lists l where l.id=list_id and l.user_id=(select auth.uid())));

create policy "reviews public read" on public.reviews for select using(true);
create policy "reviews own insert" on public.reviews for insert with check(user_id=(select auth.uid()));
create policy "reviews own update" on public.reviews for update using(user_id=(select auth.uid())) with check(user_id=(select auth.uid()));
create policy "reviews own delete" on public.reviews for delete using(user_id=(select auth.uid()));

create policy "reports own insert" on public.reports for insert with check(reporter_id=(select auth.uid()));
create policy "reports admin manage" on public.reports for all using(public.is_admin()) with check(public.is_admin());
