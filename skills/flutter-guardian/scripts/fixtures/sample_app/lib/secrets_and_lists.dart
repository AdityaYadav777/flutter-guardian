import 'dart:convert';

import 'package:flutter/material.dart';

const apiKey = 'AIzaSyA-fixture-key-not-real-0000000000';
const password = 'super-secret-password';

class SecretsAndLists extends StatelessWidget {
  const SecretsAndLists({super.key});

  @override
  Widget build(BuildContext context) {
    final decoded = jsonDecode('{"ok": true}');
    print(decoded);
    return ListView(
      children: const [
        Text('one'),
        Text('two'),
      ],
    );
  }
}

Future<void> load() async {
  await Future<void>.value();
  try {
    await Future<void>.value();
  } catch (e) {}
}
