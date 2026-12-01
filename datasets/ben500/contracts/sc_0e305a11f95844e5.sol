contract NBUNIERC20 {

     
    uint256 public deploymentTime = now;

     
    function getRemainingSecondsInLGE() public view returns (uint256) {
         return deploymentTime + (7 days) - (block.timestamp);
    }
}