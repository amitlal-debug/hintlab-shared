contract TimedCrowdsale  {
     
    uint256 public endTimestamp;

     
    function hasClosed() public view returns (bool) {
        return block.timestamp > endTimestamp;
    }
}