import 'package:flutter/material.dart';

class ChildInput extends StatefulWidget {
  const ChildInput({super.key, required this.controller});

  final TextEditingController controller;

  @override
  State<ChildInput> createState() => _ChildInputState();
}

class _ChildInputState extends State<ChildInput> {
  @override
  Widget build(BuildContext context) {
    return TextField(controller: widget.controller);
  }
}

class BadChildInput extends StatefulWidget {
  const BadChildInput({super.key, required this.controller});

  final TextEditingController controller;

  @override
  State<BadChildInput> createState() => _BadChildInputState();
}

class _BadChildInputState extends State<BadChildInput> {
  @override
  void dispose() {
    widget.controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return TextField(controller: widget.controller);
  }
}
