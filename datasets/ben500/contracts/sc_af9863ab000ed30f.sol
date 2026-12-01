contract bet_various_v2 {

    uint constant MAX_GUESS = 1000000;
    uint public betPrice = 0.01 ether;
    bytes32 private currentHash = '';

    uint private statsArraySize = 20;

    function addGuess(uint guess) external payable {
        require(msg.value == betPrice, "Incorrect bet amount");
        uint divisor = MAX_GUESS / statsArraySize;
        currentHash = sha256(block.timestamp, block.coinbase, block.difficulty, currentHash);
        return;
    }
}