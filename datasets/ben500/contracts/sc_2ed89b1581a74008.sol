contract ERC200 {

    struct InvestorLock {
        uint lockedAmount;
    }

    uint public lockStartTime;

    mapping(address => InvestorLock) private _investorLocks;
    uint public totalLockedAmount = 0;

     
    function getInvestorLockedAmount(address investorAddress) public view returns (uint) {
        uint amount = _investorLocks[investorAddress].lockedAmount;
        if (amount > 0) {
          uint currentTime = block.timestamp;
          if (currentTime <= lockStartTime) {
            return totalLockedAmount;
          }
        }
    }
}