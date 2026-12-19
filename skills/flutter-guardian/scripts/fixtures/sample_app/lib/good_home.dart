import 'package:flutter/material.dart';

class GoodHomeScreen extends StatefulWidget {
  const GoodHomeScreen({super.key});

  @override
  State<GoodHomeScreen> createState() => GoodHomeScreenState();
}

class GoodHomeScreenState extends State<GoodHomeScreen> {
  late final TextEditingController controller;
  late final ScrollController scrollController;

  @override
  void initState() {
    super.initState();

    controller = TextEditingController();
    scrollController = ScrollController();
  }

  @override
  void dispose() {
    controller.dispose();
    scrollController.dispose();

    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return TextField(controller: controller);
  }
}
