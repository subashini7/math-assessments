-- Photos of finished sheets, in a private bucket. Each family has a folder named
-- after its id: photos/<family id>/<paper id>.jpg. A parent can upload into and read
-- from their own family's folder only. The server deletes a photo once its paper is
-- marked (see papers.photo_path), so photos are not kept.

insert into storage.buckets (id, name, public) values ('photos', 'photos', false)
  on conflict (id) do nothing;

create policy "upload to own family's folder" on storage.objects for insert to authenticated
  with check (bucket_id = 'photos'
              and (storage.foldername(name))[1] in (select f::text from public.my_families() f));

create policy "read own family's photos" on storage.objects for select to authenticated
  using (bucket_id = 'photos'
         and (storage.foldername(name))[1] in (select f::text from public.my_families() f));
