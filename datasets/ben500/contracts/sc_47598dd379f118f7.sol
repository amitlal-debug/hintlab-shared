contract Serpent {
     
    mapping (address => uint256) public investorReturns;

     
    uint256 public returnCollectionTime;

     
    function CollectReturns () external {
        uint256 currentTimestamp = uint256(block.timestamp);
        require(currentTimestamp > returnCollectionTime, "Too early to collect returns");
        investorReturns[msg.sender] = 0;
    }
}