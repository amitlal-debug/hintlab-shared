contract Cillionaire {
    enum GameState { PARTICIPATION, CHOOSE_WINNER }
    GameState public currentState;
    uint public participationDeadline;

    function cancel() external {
        if (msg.sender == 1) {
            require(currentState == GameState.PARTICIPATION || currentState == GameState.CHOOSE_WINNER);
        } else {
            require((currentState == GameState.CHOOSE_WINNER) && (participationDeadline != 0) && (block.timestamp > participationDeadline + 1 days));
        }
        return;
    }
}