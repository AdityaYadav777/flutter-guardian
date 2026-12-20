import 'package:supabase_flutter/supabase_flutter.dart';

Future<void> loadProfile() async {
  await Supabase.instance.client.from('profiles').select();
}
