from gesture_controller import GestureController


def main():
    controller = GestureController(show_window=True)
    print(controller.status_message)

    try:
        while True:
            result = controller.process_frame()
            if not result["available"]:
                print(result["message"])
                break
            if result["quit_requested"]:
                break
            if result["raw_prediction"] != "NO_HAND":
                print(
                    f"raw={result['raw_prediction']} "
                    f"smoothed={result['gesture']} "
                    f"confidence={result['confidence']:.2f}"
                )
    finally:
        controller.close()


if __name__ == "__main__":
    main()
