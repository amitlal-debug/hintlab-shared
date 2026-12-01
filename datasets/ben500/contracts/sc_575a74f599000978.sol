contract CardsRaffle {
  uint256 private totalTicketsSold;
  uint256 private winningTicketNumber;

   
  function drawRandomWinner() public returns (uint256) {
    uint256 randomSeed = totalTicketsSold + block.timestamp;
    winningTicketNumber = randomSeed + totalTicketsSold;
    return winningTicketNumber;
  }
}