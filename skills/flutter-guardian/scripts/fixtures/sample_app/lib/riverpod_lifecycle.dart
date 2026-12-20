import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

final searchControllerProvider = Provider.autoDispose<TextEditingController>((ref) {
  final controller = TextEditingController();
  ref.onDispose(controller.dispose);
  return controller;
});

final leakyControllerProvider = Provider.autoDispose<TextEditingController>((ref) {
  return TextEditingController();
});

final updatesProvider = Provider.autoDispose<void>((ref) {
  final subscription = Stream<int>.periodic(const Duration(seconds: 1)).listen((_) {});
  ref.onDispose(subscription.cancel);
});

class SearchBox extends ConsumerWidget {
  const SearchBox({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final controller = ref.watch(searchControllerProvider);
    ref.listen(updatesProvider, (_, __) {});
    return TextField(controller: controller);
  }
}
