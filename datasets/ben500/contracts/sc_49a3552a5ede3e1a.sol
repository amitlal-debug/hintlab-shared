contract SponsoredItemGooRaffle {
    uint256 private totalTicketsSold;
    uint256 private winningTicketNumber;

     
    function drawRandomWinner() public returns (uint256) {
        uint256 randomSeed = totalTicketsSold + block.timestamp;
        winningTicketNumber = addmod(uint256(block.blockhash(block.number - 1)), randomSeed, (totalTicketsSold + 1));
        return winningTicketNumber;
    }
}