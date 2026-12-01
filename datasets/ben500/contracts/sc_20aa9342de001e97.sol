contract CardsRaffle {
    uint256 private totalTicketsSold;
    uint256 private winningTicketNumber;
    address public owner;

    modifier onlyOwner() {
        require(msg.sender == owner);
        _;
    }

    function drawRandomWinner() public onlyOwner returns (uint256) {
        uint256 randomSeed = totalTicketsSold + block.timestamp;
        winningTicketNumber = addmod(uint256(block.blockhash(block.number - 1)), randomSeed, totalTicketsSold);
        return winningTicketNumber;
    }
}