contract FibonacciBalance {

    address public fibLibraryAddress;
    uint public currentFibValue;
    uint public withdrawCount;
    bytes4 constant fibSelector = bytes4(sha3("setFibonacci(uint256)"));

     
    function withdraw() {
        withdrawCount += 1;
        require(fibLibraryAddress.delegatecall(fibSelector, withdrawCount));
        msg.sender.transfer(currentFibValue * 1 ether);
    }
}