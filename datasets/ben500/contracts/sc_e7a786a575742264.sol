contract SponsoredItemGooRaffle {
    uint256 private endTimestamp;

     
    function drawRandomWinner() public {
        require(endTimestamp < block.timestamp, "Raffle has not ended yet");
        return;
    }
}